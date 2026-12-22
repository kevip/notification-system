from types import SimpleNamespace
from unittest.mock import AsyncMock

import pytest

from notification_system.strategies import email_strategy

pytestmark = pytest.mark.anyio


async def test_email_builds_message_from_recipient(monkeypatch):
    send = AsyncMock()
    monkeypatch.setattr(email_strategy.FastMail, "send_message", send)
    recipient = SimpleNamespace(
        destination="ana@example.com",
        metadata_='{"recipient_name": "Ana", "subject": "Welcome"}',
        notification=SimpleNamespace(title="Title", content="Content"),
    )

    await email_strategy.EmailStrategy().notify(recipient)

    message = send.await_args.args[0]
    assert message.subject == "Welcome"
    assert "ana@example.com" in str(message.recipients)
    assert message.template_body == {
        "title": "Title",
        "content": "Content",
        "recipient_name": "Ana",
    }
