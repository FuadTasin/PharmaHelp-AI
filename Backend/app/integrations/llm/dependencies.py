from functools import lru_cache
from typing import Annotated

from fastapi import Depends

from app.core.config import get_settings
from app.integrations.llm.base import LLMClient
from app.integrations.llm.gemini import GeminiLLMClient

settings=get_settings()

@lru_cache
def get_llm_client() -> LLMClient:
    return GeminiLLMClient(
        api_key=settings.GEMINI_API_KEY.get_secret_value(),
        model=settings.GEMINI_MODEL,
    )


LLMClientDep = Annotated[LLMClient, Depends(get_llm_client)]