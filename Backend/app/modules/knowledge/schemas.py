import uuid

from pydantic import BaseModel, ConfigDict, Field


class DocumentIngestRequest(BaseModel):
    source_doc: str = Field(..., min_length=1, max_length=255)
    content: str = Field(..., min_length=10)


class DocumentIngestResponse(BaseModel):
    source_doc: str
    chunks_stored: int


class KnowledgeSearchResult(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    source_doc: str
    chunk_index: int
    content: str
    similarity: float