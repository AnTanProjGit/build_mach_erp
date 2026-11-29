"""Shared pytest fixtures for SpecialTech AI ERP backend tests."""

import asyncio
from typing import AsyncGenerator, Generator

import pytest
import pytest_asyncio
from httpx import ASGITransport, AsyncClient
from sqlalchemy.ext.asyncio import (
    AsyncEngine,
    AsyncSession,
    async_sessionmaker,
    create_async_engine,
)
from sqlalchemy.orm import sessionmaker

from app.main import app
from app.core.config import get_settings
from app.core.database import get_db, Base
from app.models import *  # noqa: F403 — all 56 ORM models


# ── Test database URL (uses separate test DB) ──────────────────────────────
TEST_DATABASE_URL = "postgresql+asyncpg://postgres:postgres@localhost:5432/st_erp_test"


@pytest.fixture(scope="session")
def event_loop() -> Generator[asyncio.AbstractEventLoop, None, None]:
    """Create a single event loop for the test session."""
    loop = asyncio.new_event_loop()
    yield loop
    loop.close()


@pytest_asyncio.fixture(scope="session")
async def test_engine() -> AsyncGenerator[AsyncEngine, None]:
    """Create a test database engine and create all tables."""
    engine = create_async_engine(
        TEST_DATABASE_URL,
        echo=False,
        pool_pre_ping=True,
        pool_size=5,
        max_overflow=10,
    )

    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

    try:
        yield engine
    finally:
        async with engine.begin() as conn:
            await conn.run_sync(Base.metadata.drop_all)
        await engine.dispose()


@pytest_asyncio.fixture(scope="session")
async def test_db_session(test_engine: AsyncEngine) -> AsyncGenerator[AsyncSession, None]:
    """Provide a transactional test session."""
    async_session = async_sessionmaker(
        bind=test_engine,
        class_=AsyncSession,
        expire_on_commit=False,
        autoflush=False,
    )

    async with async_session() as session:
        yield session


@pytest_asyncio.fixture
async def client(
    test_engine: AsyncEngine,
    test_db_session: AsyncSession,
) -> AsyncGenerator[AsyncClient, None]:
    """Test HTTP client with overridden database session."""

    async def override_get_db() -> AsyncGenerator[AsyncSession, None]:
        yield test_db_session

    app.dependency_overrides[get_db] = override_get_db

    transport = ASGITransport(app=app)
    async with AsyncClient(
        transport=transport,
        base_url="http://test",
        timeout=10,
    ) as ac:
        yield ac

    app.dependency_overrides.clear()


@pytest.fixture
def valid_user_data() -> dict:
    """Valid user registration/login payload."""
    return {
        "email": "test@example.com",
        "password": "TestPass123!",
        "full_name": "Test User",
        "role": "fleet_manager",
        "phone": "+7 (999) 000-00-00",
    }


@pytest.fixture
def valid_login_data() -> dict:
    """Valid login payload."""
    return {
        "username": "admin@specialtech.ru",
        "password": "test_password_for_bootstrap",
    }
