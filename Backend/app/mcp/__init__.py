from collections.abc import AsyncIterator
from contextlib import asynccontextmanager

from fastapi import FastAPI

from app.mcp.server import mcp_asgi_app, server, session_manager


@asynccontextmanager
async def mcp_lifespan(_app: FastAPI) -> AsyncIterator[None]:
    async with session_manager.run():
        yield


__all__ = ["server", "session_manager", "mcp_asgi_app", "mcp_lifespan"]