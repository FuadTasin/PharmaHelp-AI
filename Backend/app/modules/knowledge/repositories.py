from sqlalchemy import delete, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.modules.knowledge.models import KnowledgeChunk


class KnowledgeRepository:
    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def delete_by_source(self, source_doc: str) -> None:
        stmt = delete(KnowledgeChunk).where(KnowledgeChunk.source_doc == source_doc)
        await self.session.execute(stmt)
        await self.session.flush()

    async def bulk_create(self, chunks: list[KnowledgeChunk]) -> list[KnowledgeChunk]:
        self.session.add_all(chunks)
        await self.session.flush()
        return chunks

    async def search_similar(
        self,
        query_embedding: list[float],
        top_k: int = 4,
    ) -> list[tuple[KnowledgeChunk, float]]:
        distance_expr = KnowledgeChunk.embedding.cosine_distance(query_embedding).label(
            "distance"
        )
        stmt = select(KnowledgeChunk, distance_expr).order_by(distance_expr).limit(top_k)
        rows = (await self.session.execute(stmt)).all()
        return [(row[0], float(row[1])) for row in rows]