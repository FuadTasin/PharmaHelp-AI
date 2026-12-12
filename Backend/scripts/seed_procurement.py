import asyncio
from decimal import Decimal

from sqlalchemy import select

from app.db.session import SessionLocal
from app.modules.inventory.models import MedicineBatch
from app.modules.procurement.models import PurchaseRequest
from app.modules.users.models import User


async def seed_procurement() -> None:
    async with SessionLocal() as session:
        existing = (
            await session.execute(select(PurchaseRequest).limit(1))
        ).scalar_one_or_none()
        if existing is not None:
            print("Purchase requests already seeded, skipping.")
            return

        staff = (
            await session.execute(
                select(User).where(User.email == "staff@pharmastock.ai")
            )
        ).scalar_one_or_none()

        seclo = (
            await session.execute(
                select(MedicineBatch).where(MedicineBatch.brand_name == "Seclo 20mg")
            )
        ).scalar_one_or_none()

        napa = (
            await session.execute(
                select(MedicineBatch).where(
                    MedicineBatch.brand_name == "Napa Extend 665mg"
                )
            )
        ).scalar_one_or_none()

        requests = [
            PurchaseRequest(
                batch_id=seclo.id if seclo else None,
                medicine_name="Seclo 20mg",
                supplier_name="Square Pharma",
                recommended_quantity=330,
                ec_bdt=Decimal("15840.00"),
                reason="Projected stockout in ~6.4 days based on 420 units/30d velocity.",
                status="pending",
                created_by=staff.id if staff else None,
            ),
            PurchaseRequest(
                batch_id=napa.id if napa else None,
                medicine_name="Napa Extend 665mg",
                supplier_name="Beximco Pharma",
                recommended_quantity=480,
                ec_bdt=Decimal("10800.00"),
                reason="High-velocity pain reliever below 15-day safety buffer.",
                status="approved",
                created_by=staff.id if staff else None,
            ),
        ]

        session.add_all(requests)
        await session.commit()
        print(f"Procurement seed complete: {len(requests)} inserted.")


if __name__ == "__main__":
    asyncio.run(seed_procurement())
