from backend.services import telegram_service
from backend.services import email_service
from backend.services import sms_service


def test_telegram_service_fails_cleanly_without_bot_token(monkeypatch):
    monkeypatch.setattr(telegram_service, "TELEGRAM_BOT_TOKEN", None)
    monkeypatch.setattr(telegram_service, "TELEGRAM_CHAT_ID", "school-chat")

    result = telegram_service.send_telegram_message(
        recipients=["school-chat"],
        subject="Alert",
        body="Body",
    )

    assert result["ok"] is False
    assert result["channel"] == "telegram"
    assert result["results"][0]["status"] == "failed"
    assert "TELEGRAM_BOT_TOKEN" in result["error"]


def test_telegram_service_uses_default_chat_when_recipient_list_empty(monkeypatch):
    posts = []

    class FakeResponse:
        status_code = 200
        text = "OK"

    monkeypatch.setattr(telegram_service, "TELEGRAM_BOT_TOKEN", "token")
    monkeypatch.setattr(telegram_service, "TELEGRAM_CHAT_ID", "default-chat")
    monkeypatch.setattr(
        telegram_service.requests,
        "post",
        lambda url, json, timeout: posts.append((url, json, timeout)) or FakeResponse(),
    )

    result = telegram_service.send_telegram_message(
        recipients=[],
        subject="Alert",
        body="Body",
    )

    assert result["ok"] is True
    assert result["results"] == [{"recipient": "default-chat", "status": "sent"}]
    assert posts[0][1]["chat_id"] == "default-chat"


def test_email_service_fails_cleanly_without_configuration(monkeypatch):
    monkeypatch.setattr(email_service, "MOCK_EMAIL_DELIVERY", False)
    monkeypatch.setattr(email_service, "SENDGRID_API_KEY", None)
    monkeypatch.setattr(email_service, "FROM_EMAIL", None)
    monkeypatch.setattr(email_service, "SendGridAPIClient", None)

    result = email_service.send_email_message(
        to_emails=["parent@example.com"],
        subject="Alert",
        body="Body",
    )

    assert result["ok"] is False
    assert result["channel"] == "email"
    assert result["results"][0]["recipient"] == "parent@example.com"
    assert result["results"][0]["status"] == "failed"

def test_sms_service_includes_translations_in_macrodroid_payload(monkeypatch):
    calls = []

    class FakeResponse:
        status_code = 200
        text = "OK"

    monkeypatch.setattr(sms_service, "MOCK_SMS_DELIVERY", False)

    monkeypatch.setattr(
        sms_service,
        "MACRODROID_WEBHOOK_URL",
        "https://macro.example/hook",
    )
    monkeypatch.setattr(
        sms_service,
        "public_backend_url",
        "https://api.example",
    )
    monkeypatch.setattr(
        sms_service.uuid,
        "uuid4",
        lambda: "message-1",
    )

    def fake_get(url, params, timeout):
        calls.append({
            "url": url,
            "params": params,
            "timeout": timeout,
        })
        return FakeResponse()

    monkeypatch.setattr(sms_service.requests, "get", fake_get)

    result = sms_service.send_sms_message(
        recipients=["0949740142"],
        subject="Alert",
        body="English draft body.",
        translations={
            "vi": {
                "subject": "Cảnh báo",
                "body": "Nội dung tiếng Việt.",
            },
            "ko": {
                "subject": "알림",
                "body": "한국어 메시지.",
            },
        },
    )

    assert result["ok"] is True
    assert calls[0]["url"] == "https://macro.example/hook"

    sms_message = calls[0]["params"]["sms_message"]

    assert "Alert" in sms_message
    assert "English draft body." in sms_message
    assert "--- VI ---" in sms_message
    assert "Cảnh báo" in sms_message
    assert "Nội dung tiếng Việt." in sms_message
    assert "--- KO ---" in sms_message
    assert "알림" in sms_message
    assert "한국어 메시지." in sms_message

    assert calls[0]["params"]["BASE_URL"] == "https://api.example"
    assert calls[0]["params"]["base_url"] == "https://api.example"

def test_email_service_mock_delivery_does_not_call_sendgrid(monkeypatch):
    class FailingSendGridClient:
        def __init__(self, *args, **kwargs):
            raise AssertionError("SendGrid must not be constructed in mock mode")

    monkeypatch.setattr(email_service, "MOCK_EMAIL_DELIVERY", True)
    monkeypatch.setattr(email_service, "SendGridAPIClient", FailingSendGridClient)

    result = email_service.send_email_message(
        to_emails=["parent@example.com"],
        subject="Alert",
        body="Body",
    )

    assert result["ok"] is True
    assert result["mock"] is True
    assert result["results"] == [
        {
            "recipient": "parent@example.com",
            "status": "sent",
            "provider": "sendgrid-mock",
            "mock": True,
        }
    ]


def test_sms_service_mock_delivery_does_not_call_macrodroid(monkeypatch):
    def fail_get(*args, **kwargs):
        raise AssertionError("MacroDroid must not be called in mock mode")

    monkeypatch.setattr(sms_service, "MOCK_SMS_DELIVERY", True)
    monkeypatch.setattr(sms_service.requests, "get", fail_get)

    result = sms_service.send_sms_message(
        recipients=["0949740142"],
        subject="Alert",
        body="Body",
    )

    assert result["ok"] is True
    assert result["mock"] is True
    assert result["results"][0]["recipient"] == "0949740142"
    assert result["results"][0]["status"] == "delivered"
    assert result["results"][0]["provider"] == "macrodroid-mock"
    assert result["results"][0]["mock"] is True

def test_sms_format_skips_empty_or_invalid_translation_sections():
    sms_message = sms_service._format_sms_message(
        subject="Alert",
        body="English body.",
        translations={
            "vi": {"subject": "", "body": ""},
            "ko": None,
            "cn": {"subject": "通知", "body": "正文"},
        },
    )

    assert "Alert" in sms_message
    assert "English body." in sms_message
    assert "--- VI ---" not in sms_message
    assert "--- KO ---" not in sms_message
    assert "--- CN ---" in sms_message
    assert "通知" in sms_message
    assert "正文" in sms_message