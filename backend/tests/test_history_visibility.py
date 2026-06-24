from types import SimpleNamespace

from backend.services.history_visibility import is_visible_delivery_message


def test_visible_delivery_message_allows_sent_channel_records():
    message = SimpleNamespace(message_type="email_sent", status="sent")

    assert is_visible_delivery_message(message) is True


def test_visible_delivery_message_blocks_draft_records():
    message = SimpleNamespace(message_type="draft", status="draft")

    assert is_visible_delivery_message(message) is False


def test_visible_delivery_message_blocks_failed_delivery_records():
    message = SimpleNamespace(message_type="sms_sent", status="failed")

    assert is_visible_delivery_message(message) is False