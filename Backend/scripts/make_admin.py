import asyncio
import sys

from sqlalchemy import select

from app.db.session import SessionLocal
from app.modules.users.models import Role, User


async def promote_to_admin(email: str) -> None:
    async with SessionLocal() as session:
        stmt = select(User).where(User.email == email.lower())
        user = (await session.execute(stmt)).scalar_one_or_none()
        if user is None:
            print(f"User '{email}' not found.")
            return

        user.role = Role.ADMIN
        await session.commit()
        print(f"Promoted '{user.email}' to admin.")


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python -m scripts.make_admin <user_email>")
        sys.exit(1)
    asyncio.run(promote_to_admin(sys.argv[1]))