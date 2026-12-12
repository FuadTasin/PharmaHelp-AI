import json
from typing import Any
import uuid

from mcp import types
from mcp.server.lowlevel import Server
from mcp.server.streamable_http_manager import (
    StreamableHTTPASGIApp,
    StreamableHTTPSessionManager,
)
from mcp.shared.exceptions import MCPError

from app.core.exceptions.errors import NotFoundError
from app.db.session import SessionLocal
from app.integrations.embeddings.dependencies import get_embedding_client
from app.modules.chat.tools import TOOLS, execute_tool
from app.modules.inventory.repositories import InventoryRepository
from app.modules.inventory.schemas import MedicineBatchResponse
from app.modules.inventory.services import InventoryService
from app.modules.knowledge.repositories import KnowledgeRepository
from app.modules.knowledge.services import KnowledgeService
from app.modules.procurement.repositories import ProcurementRepository
from app.modules.procurement.services import ProcurementService


async def list_tools(ctx, params) -> types.ListToolsResult:
    tools = [
        types.Tool(
            name=spec.name,
            description=spec.description,
            input_schema=spec.parameters,
        )
        for spec in TOOLS
    ]
    return types.ListToolsResult(tools=tools)


async def call_tool(ctx, params: types.CallToolRequestParams) -> types.CallToolResult:
    async with SessionLocal() as session:
        inventory = InventoryService(InventoryRepository(session))
        procurement = ProcurementService(ProcurementRepository(session))
        knowledge = KnowledgeService(
            KnowledgeRepository(session), get_embedding_client()
        )
        result: dict[str, Any] = await execute_tool(
            inventory,
            procurement,
            knowledge,
            params.name,
            params.arguments or {},
        )
        if "error" not in result:
            await session.commit()
    return types.CallToolResult(
        content=[types.TextContent(text=json.dumps(result, ensure_ascii=False))],
        is_error="error" in result,
    )


BATCH_URI = "pharmastock://batches/"


async def list_resources(ctx, params) -> types.ListResourcesResult:
    async with SessionLocal() as session:
        inventory = InventoryService(InventoryRepository(session))
        batches = await inventory.list_batches()
    return types.ListResourcesResult(
        resources=[
            types.Resource(
                uri=f"{BATCH_URI}{b.id}",
                name=f"{b.brand_name} ({b.batch_no})",
                mime_type="application/json",
            )
            for b in batches
        ]
    )


async def list_resource_templates(
    ctx, params
) -> types.ListResourceTemplatesResult:
    template = types.ResourceTemplate(
        uri_template=f"{BATCH_URI}{{batch_id}}",
        name="medicine_batch",
        description="One PharmaStock medicine batch (stock, 30d sales, BDT costs, expiry) as JSON.",
        mime_type="application/json",
    )
    return types.ListResourceTemplatesResult(resource_templates=[template])


async def read_resource(
    ctx, params: types.ReadResourceRequestParams
) -> types.ReadResourceResult:
    uri = str(params.uri)
    if not uri.startswith(BATCH_URI):
        raise MCPError(-32002, f"Unknown resource: {uri}")
    raw_id = uri.removeprefix(BATCH_URI)
    try:
        batch_id = uuid.UUID(raw_id)
    except ValueError as exc:
        raise MCPError(-32002, f"Invalid batch_id: {raw_id}") from exc

    async with SessionLocal() as session:
        inventory = InventoryService(InventoryRepository(session))
        try:
            batch = await inventory.get_batch(batch_id)
        except NotFoundError as exc:
            raise MCPError(-32002, str(exc)) from exc

    payload = MedicineBatchResponse.model_validate(batch).model_dump(mode="json")
    text = json.dumps(payload, ensure_ascii=False)
    return types.ReadResourceResult(
        contents=[
            types.TextResourceContents(
                uri=params.uri, mime_type="application/json", text=text
            )
        ]
    )


BRIEFING_PROMPT = types.Prompt(
    name="pharmacy_risk_briefing",
    description="Generate a stockout, expiry, and supplier price-hike briefing for a pharmacy owner.",
    arguments=[
        types.PromptArgument(name="days_threshold", required=False),
    ],
)


async def list_prompts(ctx, params) -> types.ListPromptsResult:
    return types.ListPromptsResult(prompts=[BRIEFING_PROMPT])


async def get_prompt(
    ctx, params: types.GetPromptRequestParams
) -> types.GetPromptResult:
    if params.name != BRIEFING_PROMPT.name:
        raise MCPError(-32602, f"Unknown prompt: {params.name}")
    args = params.arguments or {}
    days = args.get("days_threshold", "15")
    text = (
        f"Prepare a Pharmacy Business Intelligence briefing using a {days}-day stockout window. "
        "Call predict_stockouts, get_expiry_and_slow_movers, and detect_supplier_price_hikes, "
        "then summarize urgent restocks, expiring capital at risk in BDT, and price hikes."
    )
    return types.GetPromptResult(
        messages=[
            types.PromptMessage(role="user", content=types.TextContent(text=text))
        ]
    )


server = Server(
    "pharmastock",
    on_list_tools=list_tools,
    on_call_tool=call_tool,
    on_list_resources=list_resources,
    on_list_resource_templates=list_resource_templates,
    on_read_resource=read_resource,
    on_list_prompts=list_prompts,
    on_get_prompt=get_prompt,
)

session_manager = StreamableHTTPSessionManager(app=server)
mcp_asgi_app = StreamableHTTPASGIApp(session_manager)