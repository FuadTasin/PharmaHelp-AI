import asyncio

from mcp import ClientSession
from mcp.client.streamable_http import streamable_http_client

MCP_URL = "http://localhost:8000/mcp"


async def check_mcp() -> None:
    async with streamable_http_client(MCP_URL) as streams:
        read_stream, write_stream = streams[0], streams[1]
        async with ClientSession(read_stream, write_stream) as session:
            await session.initialize()

            # 1. Tools
            tools = await session.list_tools()
            print("Tools:", [t.name for t in tools.tools])

            report = await session.call_tool(
                "predict_stockouts", {"days_threshold": 15}
            )
            print("\nStockout Report:\n", report.content)

            # 2. Resources
            resources = await session.list_resources()
            print("\nResources count:", len(resources.resources))
            if resources.resources:
                first_uri = resources.resources[0].uri
                batch_doc = await session.read_resource(first_uri)
                print(f"\nSample Resource ({first_uri}):\n", batch_doc.contents)

            # 3. Prompts
            prompts = await session.list_prompts()
            print("\nPrompts:", [p.name for p in prompts.prompts])

            briefing = await session.get_prompt(
                "pharmacy_risk_briefing", {"days_threshold": "15"}
            )
            print("\nBriefing Prompt:\n", briefing.messages)


if __name__ == "__main__":
    asyncio.run(check_mcp())