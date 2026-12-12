import enum
import uuid
from sqlalchemy import Boolean, Enum, String
from sqlalchemy.orm import Mapped,mapped_column
from app.db.base import Base, TimeStampMixin

class Role(str,enum.Enum):
    ADMIN="admin"
    STAFF="staff"

class User(Base,TimeStampMixin):
    __tablename__="users"

    id:Mapped[uuid.UUID]=mapped_column(primary_key=True,default=uuid.uuid4)
    email:Mapped[str]=mapped_column(String(255),unique=True,index=True,nullable=False)
    full_name:Mapped[str]=mapped_column(String(100),nullable=False)
    hashed_password:Mapped[str]=mapped_column(String(250),nullable=False)
    role:Mapped[Role]=mapped_column(
        Enum(
            Role,
            native_enum=False,
            length=20,
            values_callable=lambda e:[m.value for m in e],
        ),
        default=Role.STAFF,
        server_default=Role.STAFF.value,
        nullable=False
    )
    is_active:Mapped[bool]=mapped_column(Boolean,default=True,server_default="true")
