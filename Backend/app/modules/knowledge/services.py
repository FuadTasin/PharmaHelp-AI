from app.integrations.embeddings.client import EmbeddingClient
from app.modules.knowledge.models import KnowledgeChunk
from app.modules.knowledge.repositories import KnowledgeRepository
from app.modules.knowledge.schemas import (
    DocumentIngestRequest,
    DocumentIngestResponse,
    KnowledgeSearchResult,
)


def split_text_into_chunks(
    text: str,
    max_chars: int = 700,
    overlap_chars: int = 100,
) -> list[str]:
    paragraphs = [p.strip() for p in text.split("\n\n") if p.strip()]
    chunks: list[str] = []
    current = ""

    for para in paragraphs:
        if len(current) + len(para) + 2 <= max_chars:
            current = f"{current}\n\n{para}".strip()
        else:
            if current:
                chunks.append(current)
                tail = current[-overlap_chars:] if overlap_chars > 0 else ""
                current = f"{tail}\n\n{para}".strip()
            else:
                # Single paragraph longer than max_chars
                for i in range(0, len(para), max_chars - overlap_chars):
                    chunks.append(para[i : i + max_chars])
                current = ""

    if current:
        chunks.append(current)

    return chunks


class KnowledgeService:
    def __init__(
        self,
        repo: KnowledgeRepository,
        embedding_client: EmbeddingClient,
    ) -> None:
        self.repo = repo
        self.embedding_client = embedding_client

    async def ingest_document(
        self, payload: DocumentIngestRequest
    ) -> DocumentIngestResponse:
        chunks_text = split_text_into_chunks(payload.content)
        vectors = await self.embedding_client.embed_batch(chunks_text)

        # Re-ingest safely without creating duplicate chunks
        await self.repo.delete_by_source(payload.source_doc)

        records = [
            KnowledgeChunk(
                source_doc=payload.source_doc,
                chunk_index=idx,
                content=chunk_text,
                embedding=vector,
            )
            for idx, (chunk_text, vector) in enumerate(zip(chunks_text, vectors))
        ]
        await self.repo.bulk_create(records)

        return DocumentIngestResponse(
            source_doc=payload.source_doc,
            chunks_stored=len(records),
        )

    async def search(
        self,
        query: str,
        top_k: int = 4,
        min_similarity: float = 0.45,
    ) -> list[KnowledgeSearchResult]:
        query_vector = await self.embedding_client.embed_text(query)
        rows = await self.repo.search_similar(query_vector, top_k=top_k)

        results: list[KnowledgeSearchResult] = []
        for chunk, distance in rows:
            similarity = round(1.0 - distance, 4)
            if similarity >= min_similarity:
                results.append(
                    KnowledgeSearchResult(
                        id=chunk.id,
                        source_doc=chunk.source_doc,
                        chunk_index=chunk.chunk_index,
                        content=chunk.content,
                        similarity=similarity,
                    )
                )
        return results