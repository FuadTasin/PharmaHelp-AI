from typing import Annotated

from fastapi import Depends
from app.core.config import get_settings
from sqlalchemy.ext.asyncio import (AsyncSession,async_sessionmaker,create_async_engine)
from collections.abc import AsyncIterable

settings=get_settings()
engine=create_async_engine(
    settings.DATABASE_URL,
    pool_size=5,
    echo=settings.DEBUG,
    max_overflow=10,
    pool_pre_ping=True,
    connect_args={"server_settings": {"search_path":settings.DB_SCHEMA}}
    )

SessionLocal=async_sessionmaker(
    engine,
    class_=AsyncSession,
    expire_on_commit=False
    )

async def get_session()->AsyncIterable[AsyncSession]:
    async with SessionLocal() as session:
        try:
            yield session
            await session.commit()
        except:
            await session.rollback()
            raise

SessionDep=Annotated[AsyncSession,Depends(get_session,scope="function")]
StreamingSessionDep=Annotated[AsyncSession, Depends(get_session)]