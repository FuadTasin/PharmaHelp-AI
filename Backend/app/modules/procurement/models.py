from decimal import Decimal
import uuid
from sqlalchemy import ForeignKey, Integer, Numeric, String, Text
from sqlalchemy.orm import Mapped,mapped_column
from app.db.base import Base, TimeStampMixin


class PurchaseRequest(TimeStampMixin,Base):
    __tablename__="purchase_requests"

    id:Mapped[uuid.UUID]=mapped_column(default=uuid.uuid4,primary_key=True)
    batch_id:Mapped[uuid.UUID|None]=mapped_column(ForeignKey("medicine_batches.id",ondelete="SET NULL"),index=True,nullable=True)
    medicine_name:Mapped[str]=mapped_column(String(120),nullable=False)
    supplier_name:Mapped[str]=mapped_column(String(100),index=True,nullable=False)
    recommended_quantity:Mapped[int]=mapped_column(Integer,nullable=False)
    ec_bdt:Mapped[Decimal]=mapped_column(Numeric(12, 2),nullable=False) #estimated_cost_bdt
    status:Mapped[str]=mapped_column(String(20),default="pending",index=True,nullable=False)
    reason:Mapped[str]=mapped_column(Text,nullable=False)
    created_by:Mapped[uuid.UUID|None]=mapped_column(ForeignKey("users.id", ondelete="SET NULL"),nullable=True)
