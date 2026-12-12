import uuid

from fastapi import APIRouter, Query, status

from app.modules.procurement.dependencies import ProcurementServiceDep
from app.modules.procurement.schemas import (
    PurchaseRequestCreate,
    PurchaseRequestResponse,
    PurchaseRequestStatusUpdate,
)
from app.modules.users.dependencies import AdminUserDep, CurrentUserDep

router = APIRouter(prefix="/purchase-requests", tags=["Procurement"])


@router.post(
    "",
    response_model=PurchaseRequestResponse,
    status_code=status.HTTP_201_CREATED,
)
async def create_purchase_request(
    payload: PurchaseRequestCreate,
    service: ProcurementServiceDep,
    current_user: CurrentUserDep,
):
    return await service.create_request(payload, created_by=current_user.id)


@router.get("", response_model=list[PurchaseRequestResponse])
async def list_purchase_requests(
    service: ProcurementServiceDep,
    _user: CurrentUserDep,
    status_filter: str | None = Query(default=None, alias="status"),
    supplier_name: str | None = Query(default=None),
):
    return await service.list_requests(
        status_filter=status_filter,
        supplier_name=supplier_name,
    )


@router.get("/{request_id}", response_model=PurchaseRequestResponse)
async def get_purchase_request(
    request_id: uuid.UUID,
    service: ProcurementServiceDep,
    _user: CurrentUserDep,
):
    return await service.get_request(request_id)


@router.patch("/{request_id}/status", response_model=PurchaseRequestResponse)
async def update_purchase_request_status(
    request_id: uuid.UUID,
    payload: PurchaseRequestStatusUpdate,
    service: ProcurementServiceDep,
    _admin: AdminUserDep,
):
    return await service.update_status(request_id, payload)


@router.delete("/{request_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_purchase_request(
    request_id: uuid.UUID,
    service: ProcurementServiceDep,
    _admin: AdminUserDep,
):
    await service.delete_request(request_id)