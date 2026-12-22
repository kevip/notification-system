import os  # noqa: I001
import asyncio
from collections.abc import AsyncGenerator

os.environ["DB_URL"] = (
    "postgresql+psycopg://dbuser1:dbuser1@localhost/notificationdb_test"
)
os.environ["SECRET_KEY"] = "test-secret-key-for-testing-only"
os.environ["JWT_ALGORITHM"] = "HS256"
os.environ["ACCESS_TOKEN_EXPIRE_MINUTES"] = "30"

os.environ["MAIL_USERNAME"] = "testerson"
os.environ["MAIL_PASSWORD"] = "mail-password"
os.environ["MAIL_PORT"] = "587"
os.environ["MAIL_SERVER"] = "smtp.gmail.com"
os.environ["MAIL_FROM_NAME"] = "jhon doe"
os.environ["MAIL_FROM"] = "tester@testerson.com"

os.environ["TWILIO_API_KEY"] = "twilio-api-key"
os.environ["TWILIO_API_SECRET"] = "twilio-api-secret"
os.environ["TWILIO_ACCOUNT_SID"] = "twilio-account-sid"
os.environ["TWILIO_FROM_NUMBER"] = "+17372508034"
os.environ["FIREBASE_CREDENTIALS_PATH"] = "secrets/serviceAccountKey.json"

import pytest  # noqa: I001
from httpx import ASGITransport, AsyncClient
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine
from sqlalchemy.pool import NullPool

from database import Base, get_db
from main import app
from auth.models import User
from dependencies import get_current_user

pytest_plugins = ["anyio"]


@pytest.fixture(scope="session")
def anyio_backend():
    return "asyncio", {"loop_factory": asyncio.SelectorEventLoop}


@pytest.fixture(scope="session")
def test_engine():
    engine = create_async_engine(
        os.environ["DB_URL"],
        poolclass=NullPool,
    )
    return engine


@pytest.fixture(scope="session")
async def setup_database(test_engine):
    async with test_engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

    yield

    async with test_engine.begin() as conn:
        await conn.run_sync(Base.metadata.drop_all)

    await test_engine.dispose()


@pytest.fixture
async def db_session(test_engine, setup_database) -> AsyncGenerator[AsyncSession]:
    conn = await test_engine.connect()
    trans = await conn.begin()
    test_async_session = async_sessionmaker(
        bind=conn,
        join_transaction_mode="create_savepoint",
        class_=AsyncSession,
        expire_on_commit=False,
    )
    async with test_async_session() as session:
        try:
            yield session
        finally:
            await session.close()
            await trans.rollback()
            await conn.close()


@pytest.fixture
async def client(db_session: AsyncSession) -> AsyncGenerator[AsyncClient]:
    async def override_get_db():
        yield db_session

    app.dependency_overrides[get_db] = override_get_db
    app.dependency_overrides[get_current_user] = lambda: current_user

    async with AsyncClient(
        transport=ASGITransport(app=app), base_url="http://test"
    ) as ac:
        yield ac
    app.dependency_overrides.clear()


@pytest.fixture
async def current_user(db_session: AsyncSession):
    user = User(
        first_name="john",
        last_name="doe",
        username="testerson",
        email="tester@testerson.com",
        password_hash="admin123",
    )
    db_session.add(user)

    await db_session.flush()

    return user
