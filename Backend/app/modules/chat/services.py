from app.integrations.llm.base import LLMClient
from app.modules.chat.prompts import PHARMASTOCK_SYSTEM_PROMPT
from app.modules.chat.schemas import ChatRequest, ChatResponse
from app.modules.chat.tools import build_chat_tools
from app.modules.inventory.services import InventoryService
from app.modules.knowledge.services import KnowledgeService
from app.modules.procurement.services import ProcurementService


class ChatService:
    def __init__(
        self,
        llm_client: LLMClient,
        inventory_service: InventoryService,
        procurement_service: ProcurementService,
        knowledge_service: KnowledgeService,
    ) -> None:
        self.llm_client = llm_client
        self.inventory_service = inventory_service
        self.procurement_service = procurement_service
        self.knowledge_service = knowledge_service

    async def chat(self, payload: ChatRequest) -> ChatResponse:
        tools = build_chat_tools(
            inventory_service=self.inventory_service,
            procurement_service=self.procurement_service,
            knowledge_service=self.knowledge_service,
        )
        messages = [msg.model_dump() for msg in payload.messages]
        reply = await self.llm_client.generate(
            messages=messages,
            system_prompt=PHARMASTOCK_SYSTEM_PROMPT,
            tools=tools,
        )
        return ChatResponse(reply=reply)