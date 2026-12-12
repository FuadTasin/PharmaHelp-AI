import asyncio
from datetime import date
from decimal import Decimal
import json
from pathlib import Path

from sqlalchemy import select

from app.db.session import SessionLocal
from app.modules.inventory.models import MedicineBatch

DATA_FILE = Path(__file__).parent / "data" / "medicine_batches.json"


async def seed_batches() -> None:
    raw_items = json.loads(DATA_FILE.read_text(encoding="utf-8"))
    inserted = 0
    skipped = 0

    async with SessionLocal() as session:
        for item in raw_items:
            stmt = select(MedicineBatch).where(
                MedicineBatch.batch_no == item["batch_no"],
                MedicineBatch.brand_name == item["brand_name"],
                MedicineBatch.supplier_name == item["supplier_name"],
            )
            exists = (await session.execute(stmt)).scalar_one_or_none()
            if exists is not None:
                skipped += 1
                continue

            batch = MedicineBatch(
                batch_no=item["batch_no"],
                brand_name=item["brand_name"],
                generic_name=item["generic_name"],
                supplier_name=item["supplier_name"],
                stock_quantity=item["stock_quantity"],
                usl_30d=Decimal(item["usl_30d"]),
                cuc_bdt=Decimal(item["cuc_bdt"]),
                puc_bdt=Decimal(item["puc_bdt"]),
                expiry_date=date.fromisoformat(item["expiry_date"]),
            )
            session.add(batch)
            inserted += 1

        await session.commit()

    print(f"Seed complete: {inserted} inserted, {skipped} skipped.")


if __name__ == "__main__":
    asyncio.run(seed_batches())