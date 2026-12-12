from datetime import date
import uuid
from sqlalchemy import or_, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.modules.inventory.models import MedicineBatch


class InventoryRepository:
    def __init__(self,session:AsyncSession)->None:
        self.session=session

    async def create(self, batch: MedicineBatch) -> MedicineBatch:
        self.session.add(batch)
        await self.session.flush()
        await self.session.refresh(batch)
        return batch

    async def get_by_id(self, batch_id: uuid.UUID) -> MedicineBatch | None:
        stmt = select(MedicineBatch).where(MedicineBatch.id == batch_id)
        return await self.session.scalar(stmt)
    
    async def get_by_composite_key(self,batch_no:str,brand_name:str,supplier_name:str)->MedicineBatch|None:
        stmt=select(MedicineBatch).where(MedicineBatch.batch_no==batch_no,MedicineBatch.brand_name==brand_name,MedicineBatch.supplier_name==supplier_name)
        return await self.session.scalar(stmt)

    async def list_batches(self,search:str|None=None,supplier_name:str|None=None,expiring_before:date|None=None,offset:int=0,limit:int=50)->list[MedicineBatch]:
        stmt=select(MedicineBatch)
        if search:
            pattern=f"%{search}%"
            stmt=stmt.where(or_(MedicineBatch.brand_name.ilike(pattern),MedicineBatch.generic_name.ilike(pattern),MedicineBatch.batch_no.ilike(pattern)))

        if supplier_name:
            stmt=stmt.where(MedicineBatch.supplier_name.ilike(f"%{supplier_name}%"))

        if expiring_before:
            stmt=stmt.where(MedicineBatch.expiry_date<=expiring_before)

        stmt=(stmt.order_by(MedicineBatch.expiry_date.asc()).offset(offset).limit(limit))
        return list((await self.session.scalars(stmt)).all())

    async def update(self,batch:MedicineBatch,update_data:dict)->MedicineBatch:
        for field,value in update_data.items():
            setattr(batch,field,value)
        await self.session.flush()
        await self.session.refresh(batch)
        return batch

    async def delete(self,batch:MedicineBatch)->None:
        await self.session.delete(batch)
        await self.session.flush()