import pytest
from pydantic import ValidationError

from notification_system.schemas import NotificationBase, NotificationMetadataSms


@pytest.mark.parametrize("length", [5, 100])
def test_title_accepts_length_limits(length):
    title = "a" * length

    assert NotificationBase(title=title, content="x").title == title


@pytest.mark.parametrize("length", [4, 101])
def test_title_rejects_length_out_of_limits(length):
    with pytest.raises(ValidationError) as exc:
        NotificationBase(title="a" * length, content="x")

    assert exc.value.errors()[0]["loc"] == ("title",)


def test_metadata_rejects_unknown_fields():
    with pytest.raises(ValidationError) as exc:
        NotificationMetadataSms.model_validate_json(
            '{"country_code": "+51", "unknown": 1}'
        )

    assert exc.value.errors()[0]["type"] == "extra_forbidden"
