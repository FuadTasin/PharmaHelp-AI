import uuid

from app.core.exceptions.errors import NotFoundError
from app.modules.procurement.models import PurchaseRequest
from app.modules.procurement.repositories import ProcurementRepository
from app.modules.procurement.schemas import (
    PurchaseRequestCreate,
    PurchaseRequestStatusUpdate,
)


class ProcurementService:
    def __init__(self,repo:ProcurementRepository)->None:
        self.repo=repo

    async def create_request(self,payload:PurchaseRequestCreate,created_by:uuid.UUID|None=None)->PurchaseRequest:
        req=PurchaseRequest(**payload.model_dump(),status="pending",created_by=created_by)
        return await self.repo.create(req)

    async def get_request(self,request_id:uuid.UUID)->PurchaseRequest:
        req=await self.repo.get_by_id(request_id)
        if req is None:
            raise NotFoundError(f"Purchase request {request_id} not found.")
        return req

    async def list_requests(self,status_filter:str|None=None,supplier_name:str|None=None)->list[PurchaseRequest]:
        return await self.repo.list_requests(status_filter=status_filter,supplier_name=supplier_name)

    async def update_status(self,request_id:uuid.UUID,payload:PurchaseRequestStatusUpdate)->PurchaseRequest:
        req=await self.get_request(request_id)
        return await self.repo.update_status(req,payload.status)

    async def delete_request(self,request_id:uuid.UUID)->None:
        req=await self.get_request(request_id)
        await self.repo.delete(req)