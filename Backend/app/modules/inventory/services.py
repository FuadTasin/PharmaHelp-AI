from datetime import date
import uuid

from app.core.exceptions.errors import ConflictError, NotFoundError
from app.modules.inventory.models import MedicineBatch
from app.modules.inventory.repositories import InventoryRepository
from app.modules.inventory.schemas import MedicineBatchCreate, MedicineBatchUpdate


class InventoryService:
    def __init__(self, repo: InventoryRepository) -> None:
        self.repo = repo

    async def create_batch(self, payload: MedicineBatchCreate)->MedicineBatch:
        existing=await self.repo.get_by_composite_key(batch_no=payload.batch_no,brand_name=payload.brand_name,supplier_name=payload.supplier_name)
        if existing is not None:
            raise ConflictError(
                f"Batch '{payload.batch_no}' for '{payload.brand_name}' from '{payload.supplier_name}' already exists."
            )

        batch=MedicineBatch(**payload.model_dump())
        return await self.repo.create(batch)

    async def get_batch(self,batch_id:uuid.UUID)->MedicineBatch:
        batch=await self.repo.get_by_id(batch_id)
        if batch is None:
            raise NotFoundError(f"Medicine batch {batch_id} not found.")
        return batch

    async def list_batches(
        self,
        search:str|None=None,
        supplier_name:str|None=None,
        expiring_before:date|None=None,
        )->list[MedicineBatch]:
        return await self.repo.list_batches(
            search=search,
            supplier_name=supplier_name,
            expiring_before=expiring_before,
        )

    async def update_batch(self,batch_id:uuid.UUID,payload:MedicineBatchUpdate)->MedicineBatch:
        batch=await self.get_batch(batch_id)
        update_data=payload.model_dump(exclude_unset=True)
        if not update_data:
            return batch
        return await self.repo.update(batch,update_data)

    async def delete_batch(self,batch_id:uuid.UUID)->None:
        batch=await self.get_batch(batch_id)
        await self.repo.delete(batch)