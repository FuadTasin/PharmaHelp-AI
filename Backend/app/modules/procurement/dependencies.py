from typing import Annotated
from fastapi import Depends
from app.db.session import SessionDep
from app.modules.procurement.repositories import ProcurementRepository
from app.modules.procurement.services import ProcurementService


def get_procurement_repo(session:SessionDep)->ProcurementRepository:
    return ProcurementRepository(session)

def get_procurement_service(repo:Annotated[ProcurementRepository,Depends(get_procurement_repo)])->ProcurementService:
    return ProcurementService(repo)

ProcurementServiceDep=Annotated[ProcurementService,Depends(get_procurement_service)]