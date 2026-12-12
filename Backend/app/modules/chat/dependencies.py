from typing import Annotated

from fastapi import Depends

from app.integrations.llm.dependencies import LLMClientDep
from app.modules.chat.services import ChatService
from app.modules.inventory.dependencies import InventoryServiceDep
from app.modules.knowledge.dependencies import KnowledgeServiceDep
from app.modules.procurement.dependencies import ProcurementServiceDep


def get_chat_service(
    llm_client: LLMClientDep,
    inventory_service: InventoryServiceDep,
    procurement_service: ProcurementServiceDep,
    knowledge_service: KnowledgeServiceDep,
) -> ChatService:
    return ChatService(
        llm_client=llm_client,
        inventory_service=inventory_service,
        procurement_service=procurement_service,
        knowledge_service=knowledge_service,
    )


ChatServiceDep = Annotated[ChatService, Depends(get_chat_service)]