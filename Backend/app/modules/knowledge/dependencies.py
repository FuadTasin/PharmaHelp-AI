from typing import Annotated

from fastapi import Depends

from app.db.session import SessionDep
from app.integrations.embeddings.dependencies import EmbeddingClientDep
from app.modules.knowledge.repositories import KnowledgeRepository
from app.modules.knowledge.services import KnowledgeService


def get_knowledge_repo(session: SessionDep) -> KnowledgeRepository:
    return KnowledgeRepository(session)


def get_knowledge_service(
    repo: Annotated[KnowledgeRepository, Depends(get_knowledge_repo)],
    embedding_client: EmbeddingClientDep,
) -> KnowledgeService:
    return KnowledgeService(repo=repo, embedding_client=embedding_client)


KnowledgeServiceDep = Annotated[KnowledgeService, Depends(get_knowledge_service)]