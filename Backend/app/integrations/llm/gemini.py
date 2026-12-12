from typing import Any

from google import genai
from google.genai import types

from app.integrations.llm.base import LLMClient, ToolSpec


class GeminiLLMClient(LLMClient):
    def __init__(self, api_key: str, model: str = "gemini-2.5-flash") -> None:
        self.client = genai.Client(api_key=api_key)
        self.model = model

    async def generate(
        self,
        messages: list[dict[str, str]],
        system_prompt: str,
        tools: list[ToolSpec] | None = None,
    ) -> str:
        contents: list[types.Content] = []
        for msg in messages:
            role = "model" if msg["role"] == "assistant" else "user"
            contents.append(
                types.Content(
                    role=role,
                    parts=[types.Part.from_text(text=msg["content"])],
                )
            )

        tool_map: dict[str, ToolSpec] = {t.name: t for t in (tools or [])}
        gemini_tools: list[types.Tool] | None = None
        if tool_map:
            declarations = [
                types.FunctionDeclaration(
                    name=t.name,
                    description=t.description,
                    parameters_json_schema=t.parameters,
                )
                for t in tool_map.values()
            ]
            gemini_tools = [types.Tool(function_declarations=declarations)]

        config = types.GenerateContentConfig(
            system_instruction=system_prompt,
            tools=gemini_tools,
            temperature=0.2,
        )

        # Tool-calling loop (capped at 5 rounds to prevent infinite loops)
        for _ in range(5):
            response = await self.client.aio.models.generate_content(
                model=self.model,
                contents=contents,
                config=config,
            )

            function_calls = response.function_calls
            if not function_calls:
                return response.text or "I could not generate a response."

            # Append the model's tool-call turn
            if response.candidates and response.candidates[0].content:
                contents.append(response.candidates[0].content)

            # Execute each requested tool and send results back to Gemini
            response_parts: list[types.Part] = []
            for call in function_calls:
                tool_name = call.name or ""
                tool_args: dict[str, Any] = dict(call.args or {})
                spec = tool_map.get(tool_name)

                if spec is None:
                    result: Any = {"error": f"Unknown tool: {tool_name}"}
                else:
                    try:
                        result = await spec.handler(**tool_args)
                    except Exception as exc:
                        result = {"error": str(exc)}

                response_parts.append(
                    types.Part.from_function_response(
                        name=tool_name,
                        response={"result": result},
                    )
                )

            contents.append(types.Content(role="user", parts=response_parts))

        return "Reached maximum tool-calling steps. Please refine your request."