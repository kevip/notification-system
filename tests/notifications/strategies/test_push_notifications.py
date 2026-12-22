from types import SimpleNamespace
from unittest.mock import AsyncMock

import pytest
from firebase_admin import messaging

from notification_system.strategies.push_strategy import PushStrategy

pytestmark = pytest.mark.anyio


async def test_push_reports_unregistered_token(monkeypatch):
    response = SimpleNamespace(
        success=False, exception=messaging.UnregisteredError("not registered")
    )
    send = AsyncMock(return_value=SimpleNamespace(responses=[response]))
    monkeypatch.setattr(messaging, "send_each_async", send)
    monkeypatch.setattr(PushStrategy, "_init_firebase", lambda _: None)
    recipient = SimpleNamespace(
        destination="device-token",
        metadata_="{}",
        notification=SimpleNamespace(title="Title", content="Content"),
    )

    with pytest.raises(ValueError, match="device-token"):
        await PushStrategy().notify(recipient)
