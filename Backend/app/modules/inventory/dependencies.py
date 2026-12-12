from typing import Annotated
from fastapi import Depends
from app.db.session import SessionDep
from app.modules.inventory.repositories import InventoryRepository
from app.modules.inventory.services import InventoryService

def get_inventory_repo(session:SessionDep)->InventoryRepository:
    return InventoryRepository(session)

def get_inventory_service(repo:Annotated[InventoryRepository,Depends(get_inventory_repo)])->InventoryService:
    return InventoryService(repo)

InventoryServiceDep=Annotated[InventoryService, Depends(get_inventory_service)]