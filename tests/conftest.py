import asyncio
import os
from collections.abc import AsyncGenerator, Generator

import pytest
from httpx import AsyncClient
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import get_db_session
from app.core.security import get_password_hash
from app.db.session import SessionLocal
from app.main import app
from app.models.user import User

TEST_ADMIN_EMAIL = os.getenv("TEST_ADMIN_EMAIL", "admin@test.local")
TEST_ADMIN_PASSWORD = os.getenv("TEST_ADMIN_PASSWORD", "Adm1nP@ssword!")


@pytest.fixture(scope="session")
def event_loop() -> Generator[asyncio.AbstractEventLoop, None, None]:
    loop = asyncio.new_event_loop()
    yield loop
    loop.close()


@pytest.fixture()
async def db_session() -> AsyncGenerator[AsyncSession, None]:
    async with SessionLocal() as session:
        result = await session.execute(select(User).where(User.email == TEST_ADMIN_EMAIL))
        admin = result.scalar_one_or_none()
        if not admin:
            session.add(
                User(
                    email=TEST_ADMIN_EMAIL,
                    full_name="Test Admin",
                    hashed_password=get_password_hash(TEST_ADMIN_PASSWORD),
                    roles=["admin", "manager", "viewer"],
                )
            )
            await session.commit()
        yield session


@pytest.fixture()
async def client(db_session: AsyncSession) -> AsyncGenerator[AsyncClient, None]:
    async def _override_session() -> AsyncGenerator[AsyncSession, None]:
        yield db_session

    app.dependency_overrides[get_db_session] = _override_session
    async with AsyncClient(app=app, base_url="http://testserver") as ac:
        yield ac
    app.dependency_overrides.pop(get_db_session, None)
