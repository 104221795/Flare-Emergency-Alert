from fastapi import HTTPException

from backend.api import dispatch_testing


class FakeDistributor:
    def __init__(self, result):
        self.result = result
        self.calls = []

    def send(self, **kwargs):
        self.calls.append(kwargs)
        return self.result


def test_send_test_email_uses_email_only_and_no_fallback(monkeypatch):
    fake = FakeDistributor({
        "ok": True,
        "results": {
            "email": {
                "ok": True,
                "results": [{"recipient": "parent@example.com", "status": "sent"}],
            }
        },
    })
    monkeypatch.setattr(dispatch_testing, "get_distributor_agent", lambda: fake)

    req = dispatch_testing.SendTestRequest(
        to=["parent@example.com"],
        subject="Test",
        message="Body",
        translations={},
        correlation_id="corr-test",
    )

    result = dispatch_testing.send_test_email(req)

    assert result["ok"] is True
    assert fake.calls == [{
        "platforms": ["email"],
        "recipients": {"email": ["parent@example.com"]},
        "subject": "Test",
        "body": "Body",
        "translations": {},
        "correlation_id": "corr-test",
    }]


def test_send_test_email_uses_configured_test_email_when_no_to(monkeypatch):
    monkeypatch.setattr(dispatch_testing, "TEST_EMAIL", "test@example.com")
    fake = FakeDistributor({
        "ok": True,
        "results": {"email": {"ok": True, "results": []}},
    })
    monkeypatch.setattr(dispatch_testing, "get_distributor_agent", lambda: fake)

    req = dispatch_testing.SendTestRequest(
        subject="Test",
        message="Body",
        correlation_id="corr-test",
    )

    dispatch_testing.send_test_email(req)

    assert fake.calls[0]["recipients"] == {"email": ["test@example.com"]}


def test_send_test_email_rejects_when_no_recipient_and_no_test_email(monkeypatch):
    monkeypatch.setattr(dispatch_testing, "TEST_EMAIL", None)

    req = dispatch_testing.SendTestRequest(
        subject="Test",
        message="Body",
        correlation_id="corr-test",
    )

    try:
        dispatch_testing.send_test_email(req)
    except HTTPException as exc:
        assert exc.status_code == 400
    else:
        raise AssertionError("Expected HTTPException")


def test_send_test_telegram_uses_telegram_only(monkeypatch):
    fake = FakeDistributor({
        "ok": True,
        "results": {
            "telegram": {
                "ok": True,
                "results": [{"recipient": "broadcast", "status": "sent"}],
            }
        },
    })
    monkeypatch.setattr(dispatch_testing, "get_distributor_agent", lambda: fake)

    req = dispatch_testing.SendTestRequest(
        subject="Test",
        message="Body",
        translations={"vi": {"subject": "VI", "body": "Body VI"}},
        correlation_id="corr-telegram",
    )

    result = dispatch_testing.send_test_telegram(req)

    assert result["ok"] is True
    assert fake.calls == [{
        "platforms": ["telegram"],
        "recipients": {"telegram": []},
        "subject": "Test",
        "body": "Body",
        "translations": {"vi": {"subject": "VI", "body": "Body VI"}},
        "correlation_id": "corr-telegram",
    }]

def test_get_latest_test_sms_status_returns_callback_result(monkeypatch):
    monkeypatch.setattr(
        dispatch_testing,
        "get_logs",
        lambda correlation_id=None: [
            {
                "event_type": "send_status",
                "status": "success",
                "metadata": {
                    "channel": "sms",
                    "results": [
                        {
                            "recipient": "0949740142",
                            "status": "pending",
                            "message_id": "msg-1",
                        }
                    ],
                },
                "correlation_id": correlation_id,
            },
            {
                "event_type": "send_status",
                "status": "delivered",
                "metadata": {
                    "channel": "sms",
                    "source": "sms_callback",
                    "results": [
                        {
                            "recipient": "0949740142",
                            "status": "delivered",
                            "message_id": "msg-1",
                        }
                    ],
                },
                "correlation_id": correlation_id,
            },
        ],
    )

    result = dispatch_testing.get_latest_test_sms_status("corr-test")

    assert result["status"] == "delivered"
    assert result["is_final"] is True
    assert result["results"][0]["message_id"] == "msg-1"