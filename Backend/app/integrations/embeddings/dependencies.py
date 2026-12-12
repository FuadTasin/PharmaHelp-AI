from functools import lru_cache
from typing import Annotated

from fastapi import Depends

from app.core.config import get_settings
from app.integrations.embeddings.client import EmbeddingClient

settings=get_settings()

@lru_cache
def get_embedding_client() -> EmbeddingClient:
    return EmbeddingClient(api_key=settings.GEMINI_API_KEY.get_secret_value())


EmbeddingClientDep = Annotated[EmbeddingClient, Depends(get_embedding_client)]