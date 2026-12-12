from datetime import datetime
from decimal import Decimal
from typing import Literal
import uuid
from pydantic import BaseModel, ConfigDict, Field


class PurchaseRequestCreate(BaseModel):
    batch_id:uuid.UUID|None=None
    medicine_name:str=Field(...,min_length=1,max_length=120)
    supplier_name:str=Field(...,min_length=1,max_length=100)
    recommended_quantity:int=Field(...,gt=0)
    estimated_cost_bdt:Decimal = Field(...,gt=0)
    reason:str=Field(...,min_length=3)


class PurchaseRequestStatusUpdate(BaseModel):
    status:Literal["pending","approved","rejected"]


class PurchaseRequestResponse(BaseModel):
    model_config=ConfigDict(from_attributes=True)

    id:uuid.UUID
    batch_id:uuid.UUID|None
    medicine_name:str
    supplier_name:str
    recommended_quantity:int
    ec_bdt:Decimal
    status:str
    reason:str
    created_by:uuid.UUID|None
    created_at:datetime
    updated_at:datetime