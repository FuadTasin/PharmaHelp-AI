import asyncio
from pathlib import Path

from app.db.session import SessionLocal
from app.integrations.embeddings.dependencies import get_embedding_client
from app.modules.knowledge.repositories import KnowledgeRepository
from app.modules.knowledge.schemas import DocumentIngestRequest
from app.modules.knowledge.services import KnowledgeService

POLICY_FILE = Path(__file__).parent / "data" / "policies.md"


async def ingest_policies() -> None:
    content = POLICY_FILE.read_text(encoding="utf-8")
    embedding_client = get_embedding_client()

    async with SessionLocal() as session:
        service = KnowledgeService(
            repo=KnowledgeRepository(session),
            embedding_client=embedding_client,
        )
        result = await service.ingest_document(
            DocumentIngestRequest(
                source_doc=POLICY_FILE.name,
                content=content,
            )
        )
        await session.commit()

    print(f"Ingested '{result.source_doc}': {result.chunks_stored} chunks stored.")


if __name__ == "__main__":
    asyncio.run(ingest_policies())