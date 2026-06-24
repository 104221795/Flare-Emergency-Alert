from backend.services.delivery_result_service import (
    delivery_history_status,
    latest_delivery_results,
    pending_sms_message_ids,
)


def test_delivery_history_status_failed_when_any_recipient_failed():
    result = {
        "ok": False,
        "results": [
            {"recipient": "a@example.com", "status": "failed"},
        ],
    }

    assert delivery_history_status(result) == "failed"


def test_delivery_history_status_sent_when_all_recipients_sent():
    result = {
        "ok": True,
        "results": [
            {"recipient": "a@example.com", "status": "sent"},
            {"recipient": "b@example.com", "status": "delivered"},
        ],
    }

    assert delivery_history_status(result) == "sent"


def test_delivery_history_status_pending_when_any_recipient_pending():
    result = {
        "ok": True,
        "results": [
            {"recipient": "phone", "status": "pending"},
        ],
    }

    assert delivery_history_status(result) == "pending"


def test_latest_delivery_results_keeps_last_platform_result():
    attempts = [
        {"results": {"email": {"ok": False}}},
        {"results": {"email": {"ok": True}}},
        {"results": {"telegram": {"ok": True}}},
    ]

    assert latest_delivery_results(attempts) == {
        "email": {"ok": True},
        "telegram": {"ok": True},
    }

def test_pending_sms_message_ids_returns_only_pending_ids():
    delivery_results = {
        "sms": {
            "results": [
                {"recipient": "111", "status": "pending", "message_id": "msg-1"},
                {"recipient": "222", "status": "failed", "message_id": "msg-2"},
                {"recipient": "333", "status": "pending"},
                {"recipient": "444", "status": "delivered", "message_id": "msg-4"},
            ],
        },
    }

    assert pending_sms_message_ids(delivery_results) == ["msg-1"]


def test_pending_sms_message_ids_handles_missing_sms_result():
    assert pending_sms_message_ids({}) == []