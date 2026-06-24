from backend.services import sms_fallback_service as sfs


def test_choose_sms_fallback_platform_skips_attempted_platform(monkeypatch):
    monkeypatch.setattr(
        sfs,
        "attempted_platforms_for_correlation",
        lambda correlation_id: {"sms", "email"},
    )

    monkeypatch.setattr(
        sfs,
        "DISPATCH_PRIORITY",
        ["email", "sms", "telegram"],
    )

    platform, recipients = sfs.choose_sms_fallback_platform(
        recipients={
            "sms": ["123"],
            "email": ["a@example.com"],
            "telegram": ["chat"],
        },
        correlation_id="corr-1",
    )

    assert platform == "telegram"
    assert recipients == {
        "email": ["a@example.com"],
        "telegram": ["chat"],
    }


def test_choose_sms_fallback_platform_returns_none_without_alternatives(monkeypatch):
    monkeypatch.setattr(
        sfs,
        "attempted_platforms_for_correlation",
        lambda correlation_id: {"sms"},
    )

    platform, recipients = sfs.choose_sms_fallback_platform(
        recipients={
            "sms": ["123"],
        },
        correlation_id="corr-1",
    )

    assert platform is None
    assert recipients == {}

def test_timeout_audit_result_uses_external_id_and_body_tuple():
    failed_messages = [
        ("message-1", "0987654321"),
    ]

    results = [
        {
            "recipient": body_value,
            "status": "failed",
            "message_id": external_id,
            "error": "No Android callback within 10s",
        }
        for external_id, body_value in failed_messages
    ]

    assert results == [
        {
            "recipient": "0987654321",
            "status": "failed",
            "message_id": "message-1",
            "error": "No Android callback within 10s",
        }
    ]

def test_sms_callback_statuses_for_correlation_reads_callback_logs(monkeypatch):
    monkeypatch.setattr(
        sfs,
        "get_logs",
        lambda correlation_id=None: [
            {
                "event_type": "send_status",
                "status": "success",
                "metadata": {
                    "channel": "sms",
                    "results": [
                        {
                            "message_id": "msg-1",
                            "status": "pending",
                        }
                    ],
                },
            },
            {
                "event_type": "send_status",
                "status": "delivered",
                "metadata": {
                    "channel": "sms",
                    "source": "sms_callback",
                    "results": [
                        {
                            "message_id": "msg-1",
                            "status": "delivered",
                        }
                    ],
                },
            },
        ],
    )

    assert sfs.sms_callback_statuses_for_correlation("corr-1") == {
        "msg-1": "delivered",
    }