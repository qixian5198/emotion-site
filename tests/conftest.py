"""Pytest configuration and fixtures for async tests."""
import asyncio
import pytest
from httpx import AsyncClient, ASGITransport
from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine
from sqlalchemy.orm import sessionmaker

from main import app
from database import Base, get_db
from config import settings

# Use a separate test database
TEST_DATABASE_URL = "sqlite+aiosqlite:///./test_emotion.db"


@pytest.fixture(scope="session")
def event_loop():
    """Create an instance of the default event loop for the test session."""
    loop = asyncio.get_event_loop_policy().new_event_loop()
    yield loop
    loop.close()


@pytest.fixture(scope="session")
async def test_engine():
    """Create test database engine."""
    engine = create_async_engine(
        TEST_DATABASE_URL,
        echo=False,
    )
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    yield engine
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.drop_all)
    await engine.dispose()


@pytest.fixture
async def test_db(test_engine):
    """Create a fresh database session for each test."""
    TestingSessionLocal = sessionmaker(
        test_engine,
        class_=AsyncSession,
        expire_on_commit=False,
        autocommit=False,
        autoflush=False,
    )
    async with TestingSessionLocal() as session:
        yield session
        await session.rollback()
        await session.close()


@pytest.fixture
async def client(test_db):
    """Create async HTTP client that uses the test database."""
    # Override the get_db dependency to use test database
    async def override_get_db():
        yield test_db

    app.dependency_overrides[get_db] = override_get_db

    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as ac:
        yield ac

    # Clean up
    app.dependency_overrides.clear()


@pytest.fixture
async def client_without_auth(client):
    """Client without authentication (for public endpoints)."""
    return client


class TestAuthHelper:
    """Helper methods for authentication in tests."""

    @staticmethod
    async def register_user(client: AsyncClient, email: str, username: str, password: str):
        """Register a new user and return the response."""
        response = await client.post(
            "/auth/register",
            json={"email": email, "username": username, "password": password}
        )
        return response

    @staticmethod
    async def login_user(client: AsyncClient, email: str, password: str):
        """Login user and return the token."""
        response = await client.post(
            "/auth/login",
            params={"email": email, "password": password}
        )
        return response

    @staticmethod
    def get_auth_headers(token: str):
        """Return headers with bearer token."""
        return {"Authorization": f"Bearer {token}"}
