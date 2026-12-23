from types import SimpleNamespace
from unittest.mock import AsyncMock

import pytest
from fastapi import HTTPException

from notification_system.schemas import CreateNotificationRecipient
from notification_system.service import notify

pytestmark = pytest.mark.anyio


@pytest.mark.parametrize(
    ("owner_id", "channel", "expected"),
    [(2, "email", 404), (1, "fax", 400), (1, "email", 422)],
)
async def test_notify_rejects_invalid_request(owner_id, channel, expected):
    db = AsyncMock()
    db.get.return_value = SimpleNamespace(
        user_id=owner_id, channel=SimpleNamespace(name=channel), deleted_at=None
    )
    payload = CreateNotificationRecipient(
        notification_id=1, destination="a@bb.com", metadata_="{}"
    )
    with pytest.raises(HTTPException) as exc:
        await notify(db, payload, SimpleNamespace(id=1))

    assert exc.value.status_code == expected
