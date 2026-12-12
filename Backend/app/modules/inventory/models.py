from datetime import date
from decimal import Decimal
import uuid
from sqlalchemy import (Date,Integer,Numeric,String,UniqueConstraint)
from sqlalchemy.orm import Mapped,mapped_column
from app.db.base import Base,TimeStampMixin


class MedicineBatch(Base,TimeStampMixin):
    __tablename__="medicine_batches"
    __table_args__=(
    UniqueConstraint("batch_no", "brand_name", "supplier_name", name="unique_batch_brand_supplier"),
    )

    id:Mapped[uuid.UUID]=mapped_column(primary_key=True,default=uuid.uuid4)
    batch_no:Mapped[str]=mapped_column(String(50),index=True,nullable=False)
    brand_name:Mapped[str]=mapped_column(String(100),index=True,nullable=False)
    generic_name:Mapped[str]=mapped_column(String(100),index=True,nullable=False)
    supplier_name:Mapped[str]=mapped_column(String(50),index=True,nullable=False)
    stock_quantity:Mapped[int]=mapped_column(Integer,default=0)
    usl_30d:Mapped[Decimal]=mapped_column(Numeric(10,2),default=0)
    cuc_bdt:Mapped[Decimal]=mapped_column(Numeric(10,2),default=0)
    puc_bdt:Mapped[Decimal]=mapped_column(Numeric(10,2),default=0)

    expiry_date:Mapped[date]=mapped_column(Date,index=True,nullable=False)
