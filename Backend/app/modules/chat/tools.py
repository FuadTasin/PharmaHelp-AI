from dataclasses import dataclass
from datetime import date, timedelta
from decimal import Decimal
from typing import Any
import uuid

from app.integrations.llm.base import ToolSpec
from app.modules.inventory.services import InventoryService
from app.modules.knowledge.services import KnowledgeService
from app.modules.procurement.schemas import PurchaseRequestCreate
from app.modules.procurement.services import ProcurementService


@dataclass(frozen=True)
class ToolDefinition:
    name: str
    description: str
    parameters: dict[str, Any]


# Used by both Gemini (via build_chat_tools) and MCP (via list_tools)
TOOLS: list[ToolDefinition] = [
    ToolDefinition(
        name="predict_stockouts",
        description="Find medicine batches predicted to run out of stock within the given number of days based on 30-day sales velocity.",
        parameters={
            "type": "object",
            "properties": {
                "days_threshold": {
                    "type": "integer",
                    "description": "Number of days of cover threshold (default 15).",
                }
            },
        },
    ),
    ToolDefinition(
        name="get_expiry_and_slow_movers",
        description="Find batches expiring soon and slow-moving dead stock tying up capital.",
        parameters={
            "type": "object",
            "properties": {
                "expiry_within_days": {
                    "type": "integer",
                    "description": "Flag batches expiring within this many days (default 60).",
                },
                "max_30d_sales": {
                    "type": "integer",
                    "description": "Maximum 30-day units sold to classify as a slow mover (default 5).",
                },
            },
        },
    ),
    ToolDefinition(
        name="detect_supplier_price_hikes",
        description="Compare current unit cost against previous unit cost to detect supplier price increases.",
        parameters={"type": "object", "properties": {}},
    ),
    ToolDefinition(
        name="create_purchase_request",
        description="Draft a pending purchase request for a medicine that needs restocking.",
        parameters={
            "type": "object",
            "properties": {
                "medicine_name": {"type": "string"},
                "supplier_name": {"type": "string"},
                "recommended_quantity": {"type": "integer"},
                "ec_bdt": {
                    "type": "number",
                    "description": "Estimated total order cost in BDT.",
                },
                "reason": {"type": "string"},
                "batch_id": {
                    "type": "string",
                    "description": "Optional UUID of the related medicine batch.",
                },
            },
            "required": [
                "medicine_name",
                "supplier_name",
                "recommended_quantity",
                "ec_bdt",
                "reason",
            ],
        },
    ),
    ToolDefinition(
        name="search_policies",
        description="Search pharmacy SOPs, cold-chain storage rules, supplier return windows, and DGDA compliance policies.",
        parameters={
            "type": "object",
            "properties": {
                "query": {
                    "type": "string",
                    "description": "Policy question to search.",
                }
            },
            "required": ["query"],
        },
    ),
]


def build_chat_tools(
    inventory_service: InventoryService,
    procurement_service: ProcurementService,
    knowledge_service: KnowledgeService,
) -> list[ToolSpec]:
    async def predict_stockouts(days_threshold: int = 15) -> list[dict[str, Any]]:
        batches = await inventory_service.list_batches()
        at_risk: list[dict[str, Any]] = []

        for b in batches:
            if b.usl_30d <= 0:
                continue
            avg_daily_sales = float(b.usl_30d) / 30.0
            days_left = round(b.stock_quantity / avg_daily_sales, 1)
            if days_left <= days_threshold:
                recommended_qty = max(
                    int(round(avg_daily_sales * 30)) - b.stock_quantity, 10
                )
                at_risk.append(
                    {
                        "batch_id": str(b.id),
                        "batch_no": b.batch_no,
                        "brand_name": b.brand_name,
                        "generic_name": b.generic_name,
                        "supplier_name": b.supplier_name,
                        "stock_quantity": b.stock_quantity,
                        "units_sold_last_30d": float(b.usl_30d),
                        "estimated_days_left": days_left,
                        "recommended_restock_qty": recommended_qty,
                        "estimated_restock_cost_bdt": round(
                            recommended_qty * float(b.cuc_bdt), 2
                        ),
                    }
                )

        at_risk.sort(key=lambda item: item["estimated_days_left"])
        return at_risk

    async def get_expiry_and_slow_movers(
        expiry_within_days: int = 60,
        max_30d_sales: int = 5,
    ) -> dict[str, list[dict[str, Any]]]:
        today = date.today()
        cutoff = today + timedelta(days=expiry_within_days)
        batches = await inventory_service.list_batches()

        near_expiry: list[dict[str, Any]] = []
        slow_movers: list[dict[str, Any]] = []

        for b in batches:
            if b.stock_quantity <= 0:
                continue
            if b.expiry_date <= cutoff:
                near_expiry.append(
                    {
                        "batch_no": b.batch_no,
                        "brand_name": b.brand_name,
                        "supplier_name": b.supplier_name,
                        "stock_quantity": b.stock_quantity,
                        "expiry_date": b.expiry_date.isoformat(),
                        "days_until_expiry": (b.expiry_date - today).days,
                        "capital_at_risk_bdt": round(
                            b.stock_quantity * float(b.cuc_bdt), 2
                        ),
                    }
                )
            if float(b.usl_30d) <= max_30d_sales:
                slow_movers.append(
                    {
                        "batch_no": b.batch_no,
                        "brand_name": b.brand_name,
                        "supplier_name": b.supplier_name,
                        "stock_quantity": b.stock_quantity,
                        "units_sold_last_30d": float(b.usl_30d),
                        "tied_up_capital_bdt": round(
                            b.stock_quantity * float(b.cuc_bdt), 2
                        ),
                    }
                )

        return {"near_expiry": near_expiry, "slow_movers": slow_movers}

    async def detect_supplier_price_hikes() -> list[dict[str, Any]]:
        batches = await inventory_service.list_batches()
        hikes: list[dict[str, Any]] = []

        for b in batches:
            if b.puc_bdt > 0 and b.cuc_bdt > b.puc_bdt:
                diff = float(b.cuc_bdt - b.puc_bdt)
                pct = round((diff / float(b.puc_bdt)) * 100, 2)
                hikes.append(
                    {
                        "batch_no": b.batch_no,
                        "brand_name": b.brand_name,
                        "supplier_name": b.supplier_name,
                        "previous_cost_bdt": float(b.puc_bdt),
                        "current_cost_bdt": float(b.cuc_bdt),
                        "increase_bdt": round(diff, 2),
                        "increase_percent": pct,
                    }
                )

        hikes.sort(key=lambda item: item["increase_percent"], reverse=True)
        return hikes

    async def create_purchase_request(
        medicine_name: str,
        supplier_name: str,
        recommended_quantity: int,
        ec_bdt: float,
        reason: str,
        batch_id: str | None = None,
    ) -> dict[str, Any]:
        parsed_batch_id = uuid.UUID(batch_id) if batch_id else None
        payload = PurchaseRequestCreate(
            batch_id=parsed_batch_id,
            medicine_name=medicine_name,
            supplier_name=supplier_name,
            recommended_quantity=recommended_quantity,
            estimated_cost_bdt=Decimal(str(round(ec_bdt, 2))),  # Fixed: matches schema field `ec_bdt`
            reason=reason,
        )
        created = await procurement_service.create_request(payload)
        return {
            "id": str(created.id),
            "medicine_name": created.medicine_name,
            "supplier_name": created.supplier_name,
            "recommended_quantity": created.recommended_quantity,
            "ec_bdt": float(created.ec_bdt),
            "status": created.status,
            "reason": created.reason,
        }

    async def search_policies(query: str) -> dict[str, Any]:
        hits = await knowledge_service.search(query=query, top_k=4)
        if not hits:
            return {
                "found": False,
                "message": "No matching policy found in the pharmacy knowledge base.",
                "chunks": [],
            }
        return {
            "found": True,
            "chunks": [
                {
                    "source_doc": h.source_doc,
                    "similarity": h.similarity,
                    "content": h.content,
                }
                for h in hits
            ],
        }

    handlers = {
        "predict_stockouts": predict_stockouts,
        "get_expiry_and_slow_movers": get_expiry_and_slow_movers,
        "detect_supplier_price_hikes": detect_supplier_price_hikes,
        "create_purchase_request": create_purchase_request,
        "search_policies": search_policies,
    }

    return [
        ToolSpec(
            name=t.name,
            description=t.description,
            parameters=t.parameters,
            handler=handlers[t.name],
        )
        for t in TOOLS
    ]


# Used by MCP server (`call_tool`) to execute any tool by name
async def execute_tool(
    inventory_service: InventoryService,
    procurement_service: ProcurementService,
    knowledge_service: KnowledgeService,
    name: str,
    arguments: dict[str, Any],
) -> dict[str, Any]:
    tool_map = {
        spec.name: spec.handler
        for spec in build_chat_tools(
            inventory_service=inventory_service,
            procurement_service=procurement_service,
            knowledge_service=knowledge_service,
        )
    }
    handler = tool_map.get(name)
    if handler is None:
        return {"error": f"Unknown tool: {name}"}
    try:
        data = await handler(**arguments)
        return data if isinstance(data, dict) else {"items": data}
    except Exception as exc:
        return {"error": str(exc)}