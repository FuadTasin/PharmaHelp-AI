from fastapi import Depends, FastAPI
from sqlalchemy import text
from app.core.exceptions.handlers import register_exception_handlers
from app.api.v1.router import api_router
from app.core.config import Settings, get_settings
from app.db.session import SessionDep
from app.mcp import mcp_asgi_app, mcp_lifespan
from fastapi.middleware.cors import CORSMiddleware
import os



app=FastAPI(title=get_settings().APP_NAME,lifespan=mcp_lifespan)
app.include_router(api_router)
register_exception_handlers(app)
app.mount("/mcp", mcp_asgi_app)

origins = [
    o.strip()
    for o in os.getenv("CORS_ORIGINS", "http://localhost:3000").split(",")
    if o.strip()
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)




# @app.get("/health")
# async def health(settings: Settings = Depends(get_settings)) -> dict[str, str]:
#     return {"status": "ok", "app": settings.APP_NAME}


# @app.get("/health/db")
# async def health_db(session: SessionDep) -> dict[str, str]:
#     result = await session.execute(text("SELECT version();"))
#     version = result.scalar_one()

#     ext = await session.execute(
#         text("SELECT extname FROM pg_extension WHERE extname = 'vector';")
#     )
#     has_vector = ext.scalar_one_or_none() is not None

#     return {
#         "database": "connected",
#         "version": version,
#         "has_vector": "yes" if has_vector else "no",
#     }