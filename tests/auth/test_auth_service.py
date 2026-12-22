from types import SimpleNamespace
from unittest.mock import AsyncMock

import pytest
from fastapi import HTTPException
from sqlalchemy.ext.asyncio import AsyncSession

from auth.schemas import CreateUser
from auth.security import hash_password, verify_password
from auth.service import authenticate_user, create_user

pytestmark = pytest.mark.anyio


@pytest.fixture
def db():
    return AsyncMock(spec=AsyncSession)


@pytest.fixture
def user_data():
    return CreateUser(
        first_name="john",
        last_name="doe",
        username="testerson",
        email="tester@testerson.com",
        password_hash="admin123",
    )


async def test_create_user_rejects_registered_email(db, user_data):
    db.scalar.return_value = SimpleNamespace(email=user_data.email)

    with pytest.raises(HTTPException) as exc:
        await create_user(user_data, db)

    assert exc.value.status_code == 400
    db.commit.assert_not_awaited()


async def test_create_user_stores_hashed_password(db, user_data):
    db.scalar.return_value = None

    user = await create_user(user_data, db)

    assert user.password_hash != "admin123"
    assert verify_password("admin123", user.password_hash)
    db.add.assert_called_once_with(user)
    db.commit.assert_awaited_once()


async def test_authenticate_user_returns_user_with_valid_password(db):
    stored_user = SimpleNamespace(password_hash=hash_password("admin123"))
    db.scalar.return_value = stored_user

    assert await authenticate_user(db, "a@b.com", "admin123") is stored_user


@pytest.mark.parametrize("user_exists", [True, False])
async def test_authenticate_user_rejects_invalid_credentials(db, user_exists):
    stored_user = SimpleNamespace(password_hash=hash_password("admin123"))
    db.scalar.return_value = stored_user if user_exists else None

    with pytest.raises(HTTPException) as exc:
        await authenticate_user(db, "a@b.com", "wrong-password")

    assert exc.value.status_code == 401
