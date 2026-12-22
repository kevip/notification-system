from types import SimpleNamespace
from unittest.mock import AsyncMock, Mock

import pytest

from notification_system.strategies import sms_strategy

pytestmark = pytest.mark.anyio


async def test_sms_closes_http_client_when_sending_fails(monkeypatch):
    http_client = AsyncMock()
    twilio = Mock()
    twilio.messages.create_async = AsyncMock(side_effect=RuntimeError("twilio down"))
    monkeypatch.setattr(sms_strategy, "AsyncTwilioHttpClient", lambda: http_client)
    monkeypatch.setattr(sms_strategy, "Client", Mock(return_value=twilio))

    with pytest.raises(RuntimeError, match="twilio down"):
        await sms_strategy.SmsStrategy().notify(SimpleNamespace(destination="+51999"))

    http_client.close.assert_awaited_once()
