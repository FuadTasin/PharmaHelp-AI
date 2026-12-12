import uuid

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.modules.procurement.models import PurchaseRequest


class ProcurementRepository:
    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def create(self, request: PurchaseRequest) -> PurchaseRequest:
        self.session.add(request)
        await self.session.flush()
        await self.session.refresh(request)
        return request

    async def get_by_id(self, request_id: uuid.UUID) -> PurchaseRequest | None:
        return await self.session.get(PurchaseRequest, request_id)

    async def list_requests(self,status_filter:str|None=None,supplier_name:str|None=None)->list[PurchaseRequest]:
        stmt=select(PurchaseRequest)
        if status_filter is not None:
            stmt=stmt.where(PurchaseRequest.status==status_filter)
        if supplier_name is not None:
            stmt=stmt.where(PurchaseRequest.supplier_name.ilike(f"%{supplier_name}%"))

        stmt=stmt.order_by(PurchaseRequest.created_at.desc())
        return list((await self.session.scalars(stmt)).all())

    async def update_status(self,request:PurchaseRequest,new_status:str)->PurchaseRequest:
        request.status=new_status
        await self.session.flush()
        await self.session.refresh(request)
        return request

    async def delete(self,request:PurchaseRequest)->None:
        await self.session.delete(request)
        await self.session.flush()