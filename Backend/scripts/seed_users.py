import asyncio

from sqlalchemy import select

from app.core.security import hash_password
from app.db.session import SessionLocal
from app.modules.users.models import Role, User

SEED_USERS = [
    {
        "email": "admin@pharmastock.ai",
        "full_name": "Pharmacy Admin",
        "password": "AdminPassword123!",
        "role": Role.ADMIN,
    },
    {
        "email": "staff@pharmastock.ai",
        "full_name": "Branch Pharmacist",
        "password": "StaffPassword123!",
        "role": Role.STAFF,
    },
]


async def seed_users() -> None:
    inserted = 0
    skipped = 0

    async with SessionLocal() as session:
        for item in SEED_USERS:
            stmt = select(User).where(User.email == item["email"])
            exists = (await session.execute(stmt)).scalar_one_or_none()
            if exists is not None:
                skipped += 1
                continue

            session.add(
                User(
                    email=item["email"],
                    full_name=item["full_name"],
                    hashed_password=hash_password(item["password"]),
                    role=item["role"],
                    is_active=True,
                )
            )
            inserted += 1

        await session.commit()

    print(f"Users seed complete: {inserted} inserted, {skipped} skipped.")


if __name__ == "__main__":
    asyncio.run(seed_users())
