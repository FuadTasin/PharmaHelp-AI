from datetime import date
import uuid
from fastapi import APIRouter, Query, status
from app.modules.inventory.dependencies import InventoryServiceDep
from app.modules.inventory.schemas import (MedicineBatchCreate,MedicineBatchResponse,MedicineBatchUpdate)
from app.modules.users.dependencies import AdminUserDep, CurrentUserDep

router=APIRouter(prefix="/batches",tags=["Inventory"])

@router.post("",response_model=MedicineBatchResponse,status_code=status.HTTP_201_CREATED)
async def create_batch(payload:MedicineBatchCreate,service:InventoryServiceDep):
    return await service.create_batch(payload)


@router.get("",response_model=list[MedicineBatchResponse])
async def list_batches(
    service:InventoryServiceDep,
    search:str|None=Query(default=None,description="Search brand, generic, or batch_no"),
    supplier_name:str|None=Query(default=None),
    expiring_before:date|None=Query(default=None),
    _user=CurrentUserDep
):
    return await service.list_batches(
        search=search,
        supplier_name=supplier_name,
        expiring_before=expiring_before,
    )


@router.get("/{batch_id}",response_model=MedicineBatchResponse)
async def get_batch(batch_id:uuid.UUID,service:InventoryServiceDep,_user:CurrentUserDep):
    return await service.get_batch(batch_id)


@router.patch("/{batch_id}", response_model=MedicineBatchResponse)
async def update_batch(batch_id:uuid.UUID,payload:MedicineBatchUpdate,service:InventoryServiceDep,_admin=AdminUserDep):
    return await service.update_batch(batch_id,payload)


@router.delete("/{batch_id}",status_code=status.HTTP_204_NO_CONTENT)
async def delete_batch(batch_id:uuid.UUID,service:InventoryServiceDep,_admin=AdminUserDep):
    await service.delete_batch(batch_id)