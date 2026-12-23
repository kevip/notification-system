from datetime import UTC, datetime
from types import SimpleNamespace
from unittest.mock import AsyncMock, Mock

import pytest
from fastapi import HTTPException

from notification_system.schemas import CreateNotificationRecipient, UpdateNotification
from notification_system.service import (
    notify,
    soft_delete_notification,
    update_notification,
)

pytestmark = pytest.mark.anyio

USER = SimpleNamespace(id=1)
EMAIL_METADATA = '{"recipient_name": "John", "subject": "Hi"}'
SMS_METADATA = '{"country_code": "+51"}'


@pytest.fixture
def notification():
    return SimpleNamespace(
        id=1, title="Old title", content="Old content", channel_id=1, deleted_at=None
    )


@pytest.fixture
def recipient():
    return SimpleNamespace(id=7, destination="a@b.com", metadata_=EMAIL_METADATA)


@pytest.fixture
def db(notification, recipient):
    channels = {1: SimpleNamespace(name="email"), 2: SimpleNamespace(name="sms")}
    db = AsyncMock()
    db.scalar.return_value = notification
    db.get.side_effect = lambda _, channel_id: channels.get(channel_id)
    db.scalars.return_value = Mock(all=lambda: [recipient])
    return db


async def test_update_keeps_omitted_and_null_fields(db, notification):
    data = UpdateNotification(title="New title", content=None)

    await update_notification(db, USER, 1, data)

    assert notification.title == "New title"
    assert notification.content == "Old content"
    db.commit.assert_awaited_once()


async def test_update_changes_channel_and_recipient(db, notification, recipient):
    data = UpdateNotification(
        channel_id=2,
        recipient={"id": 7, "destination": "999", "metadata_": SMS_METADATA},
    )

    await update_notification(db, USER, 1, data)

    assert notification.channel_id == 2
    assert recipient.destination == "999"
    assert recipient.metadata_ == SMS_METADATA


@pytest.mark.parametrize(
    ("data", "expected"),
    [
        ({"channel_id": 99}, 404),
        ({"recipient": {"id": 99}}, 404),
        ({"channel_id": 2}, 422),
        ({"recipient": {"id": 7, "metadata_": "{}"}}, 422),
    ],
)
async def test_update_rejects_invalid_request(db, data, expected):
    with pytest.raises(HTTPException) as exc:
        await update_notification(db, USER, 1, UpdateNotification(**data))

    assert exc.value.status_code == expected
    db.commit.assert_not_awaited()


async def test_soft_delete_sets_deleted_at(db, notification):
    await soft_delete_notification(db, USER, 1)

    assert notification.deleted_at is not None
    db.commit.assert_awaited_once()


async def test_soft_delete_rejects_missing_notification(db):
    db.scalar.return_value = None

    with pytest.raises(HTTPException) as exc:
        await soft_delete_notification(db, USER, 1)

    assert exc.value.status_code == 404
    db.commit.assert_not_awaited()


async def test_notify_rejects_deleted_notification():
    db = AsyncMock()
    db.get.return_value = SimpleNamespace(user_id=1, deleted_at=datetime.now(UTC))
    payload = CreateNotificationRecipient(
        notification_id=1, destination="a@b.com", metadata_=EMAIL_METADATA
    )

    with pytest.raises(HTTPException) as exc:
        await notify(db, payload, USER)

    assert exc.value.status_code == 404
