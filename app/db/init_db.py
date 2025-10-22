import asyncio

from app.db.session import get_session
from app.schemas.user import UserCreate
from app.services import auth as auth_service


async def init_admin_user() -> None:
    async for session in get_session():
        existing = await auth_service.authenticate_user(session, "admin@northwind.com", "YourStrong@Passw0rd")
        if existing:
            return
        payload = UserCreate(
            email="admin@northwind.com",
            full_name="Northwind Admin",
            password="YourStrong@Passw0rd",
            roles=["admin", "manager", "viewer"],
        )
        await auth_service.create_user(session, payload)
        return


def run() -> None:
    asyncio.run(init_admin_user())


if __name__ == "__main__":
    run()
