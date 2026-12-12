from fastapi import APIRouter

from app.modules.chat.dependencies import ChatServiceDep
from app.modules.chat.schemas import ChatRequest, ChatResponse

router = APIRouter(prefix="/chat", tags=["Chat"])


@router.post("", response_model=ChatResponse)
async def chat_with_agent(
    payload: ChatRequest,
    service: ChatServiceDep,
):
    return await service.chat(payload)