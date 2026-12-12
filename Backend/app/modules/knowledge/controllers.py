from fastapi import APIRouter, Query, status

from app.modules.knowledge.dependencies import KnowledgeServiceDep
from app.modules.knowledge.schemas import (
    DocumentIngestRequest,
    DocumentIngestResponse,
    KnowledgeSearchResult,
)

router = APIRouter(prefix="/knowledge", tags=["Knowledge"])


@router.post(
    "/ingest",
    response_model=DocumentIngestResponse,
    status_code=status.HTTP_201_CREATED,
)
async def ingest_document(
    payload: DocumentIngestRequest,
    service: KnowledgeServiceDep,
):
    return await service.ingest_document(payload)


@router.get("/search", response_model=list[KnowledgeSearchResult])
async def search_knowledge(
    service: KnowledgeServiceDep,
    q: str = Query(..., min_length=2, description="Policy or storage question"),
    top_k: int = Query(default=4, ge=1, le=10),
):
    return await service.search(query=q, top_k=top_k)