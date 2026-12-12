from datetime import date, datetime
from decimal import Decimal
import uuid
from pydantic import BaseModel, ConfigDict, Field

class MedicineBatchCreate(BaseModel):
    batch_no:str=Field(...,min_length=1,max_length=50)
    brand_name:str=Field(...,min_length=1,max_length=100)
    generic_name:str=Field(...,min_length=1,max_length=100)
    supplier_name:str=Field(...,min_length=1,max_length=50)
    stock_quantity:int=Field(default=0,ge=0)
    unit_sold_last_30d:Decimal=Field(default=Decimal("0"),ge=0)
    current_unit_cost_bdt:Decimal=Field(...,gt=0)
    previous_unit_cost_bdt:Decimal=Field(default=Decimal("0"),ge=0)
    expiry_date:date

class MedicineBatchUpdate(BaseModel):
    batch_no:str|None=Field(default=None,min_length=1,max_length=50)
    brand_name:str|None=Field(default=None,min_length=1,max_length=100)
    generic_name:str|None=Field(default=None,min_length=1,max_length=100)
    supplier_name:str|None=Field(default=None,min_length=1,max_length=50)
    stock_quantity:int|None=Field(default=None,ge=0)
    unit_sold_last_30d:Decimal|None=Field(None,ge=0)
    current_unit_cost_bdt:Decimal|None=Field(None,gt=0)
    previous_unit_cost_bdt:Decimal|None=Field(default=None,ge=0)
    expiry_date:date|None=None

class MedicineBatchResponse(BaseModel):
    model_config=ConfigDict(from_attributes=True)

    id:uuid.UUID
    batch_no:str
    brand_name:str
    generic_name:str
    supplier_name:str
    stock_quantity:int
    usl_30d:Decimal
    cuc_bdt:Decimal
    puc_bdt:Decimal
    expiry_date:date
    created_at:datetime
    updated_at:datetime