from fastapi import APIRouter
from app.modules.inventory.controllers import router as inventory_router
from app.modules.procurement.controllers import router as procurement_router
from app.modules.chat.controllers import router as chat_router
from app.modules.knowledge.controllers import router as knowledge_router

from app.modules.users.controllers import router as users_router

api_router=APIRouter(prefix="/v1")
api_router.include_router(inventory_router)
api_router.include_router(procurement_router)
api_router.include_router(chat_router)
api_router.include_router(knowledge_router)
api_router.include_router(users_router)