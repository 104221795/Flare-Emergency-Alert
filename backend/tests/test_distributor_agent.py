from backend.agents import distributor_agent as da


def test_distributor_sends_each_unique_platform_once(monkeypatch):
    calls = []

    monkeypatch.setattr(da, "log_event", lambda **kwargs: None)

    def fake_email(to_emails, subject, body):
        calls.append(("email", to_emails, subject, body))
        return {
            "ok": True,
            "channel": "email",
            "results": [
                {"recipient": email, "status": "sent"}
                for email in to_emails
            ],
        }

    def fake_telegram(recipients, subject, body, translations=None):
        calls.append(("telegram", recipients, subject, body, translations))
        return {
            "ok": True,
            "channel": "telegram",
            "results": [
                {"recipient": recipient, "status": "sent"}
                for recipient in recipients
            ],
        }

    monkeypatch.setattr(da, "send_email_message", fake_email)
    monkeypatch.setattr(da, "send_telegram_message", fake_telegram)

    result = da.DistributorAgent().send(
        platforms=["email", "telegram", "email"],
        recipients={
            "email": ["parent@example.com"],
            "telegram": ["school-chat"],
        },
        subject="Alert",
        body="Body",
        translations={"vi": {"subject": "VI", "body": "VI body"}},
        correlation_id="corr-1",
    )

    assert result["ok"] is True
    assert list(result["results"].keys()) == ["email", "telegram"]
    assert result["failed_platforms"] == []
    assert [call[0] for call in calls] == ["email", "telegram"]


def test_distributor_reports_failed_platform_without_retrying(monkeypatch):
    email_calls = []

    monkeypatch.setattr(da, "log_event", lambda **kwargs: None)

    def fake_email(to_emails, subject, body):
        email_calls.append(to_emails)
        return {
            "ok": False,
            "channel": "email",
            "results": [
                {"recipient": email, "status": "failed", "error": "temporary"}
                for email in to_emails
            ],
            "error": "temporary",
        }

    monkeypatch.setattr(da, "send_email_message", fake_email)

    result = da.DistributorAgent().send(
        platforms=["email"],
        recipients={"email": ["parent@example.com"]},
        subject="Alert",
        body="Body",
        correlation_id="corr-2",
    )

    assert result["ok"] is False
    assert result["failed_platforms"] == ["email"]
    assert len(email_calls) == 1, "DistributorAgent must not retry internally"


def test_distributor_rejects_missing_non_telegram_recipients(monkeypatch):
    monkeypatch.setattr(da, "log_event", lambda **kwargs: None)

    result = da.DistributorAgent().send(
        platforms=["email"],
        recipients={"telegram": ["school-chat"]},
        subject="Alert",
        body="Body",
    )

    assert result["ok"] is False
    assert result["results"]["email"]["error"] == "No recipients for email"
    assert result["failed_platforms"] == ["email"]


def test_distributor_rejects_unknown_platform():
    result = da.DistributorAgent().send(
        platforms=["carrier-pigeon"],
        recipients={"carrier-pigeon": ["nest-1"]},
        subject="Alert",
        body="Body",
    )

    assert result["ok"] is False
    assert result["failed_platforms"] == ["carrier-pigeon"]
    assert "Unknown platform" in result["results"]["carrier-pigeon"]["error"]
