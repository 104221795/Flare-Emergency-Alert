from types import SimpleNamespace

import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from urllib.parse import parse_qs, urlparse

from backend.agents import drafter_agent as drafter
from backend.database import Base
from backend.models.admin import Admin
from backend.services import diff_service
from backend.services import recipient_service
from backend.services import auth_service
from backend.services.history_service import HistoryService


def test_drafter_format_subject_normalizes_prefix_and_severity():
    assert drafter._format_subject("Critical", "[bad] fire near gym!") == "[IMMEDIATE ACTION REQUIRED] FIRE NEAR GYM"
    assert drafter._format_subject("Unknown", "bus delay.") == "[IMPORTANT NOTICE] BUS DELAY"


def test_drafter_parse_response_handles_json_and_fallback():
    severity, subject, body, used_fallback = drafter._parse_response(
        '{"severity":"High","subject":"school closure","body":"Please pick up students."}',
        details="storm",
    )

    assert severity == "High"
    assert subject == "[URGENT] SCHOOL CLOSURE"
    assert body == "Please pick up students."
    assert used_fallback is False

    severity, subject, body, used_fallback = drafter._parse_response("", details="power outage")
    assert severity == "Medium"
    assert subject.startswith("[IMPORTANT NOTICE]")
    assert "power outage" in body
    assert used_fallback is True


def test_diff_service_reports_risk_and_changed_segments():
    result = diff_service.build_diff(
        "Dear families\n\nSchool is open",
        "Dear families\n\nSchool is closed today",
    )

    assert result["risk"] in {"low", "moderate", "high"}
    assert result["added_count"] >= 1
    assert any(segment["changed"] for segment in result["draft_segments"])


def test_recipient_service_filters_email_and_phone_scope(monkeypatch):
    recipients = [
        SimpleNamespace(email="admin@example.com", phone_number="111", department="Office"),
        SimpleNamespace(email="teacher@example.com", phone_number="222", department="Science"),
        SimpleNamespace(email="", phone_number="", department="Science"),
    ]

    monkeypatch.setattr(recipient_service, "get_active_recipients", lambda db: recipients)

    assert recipient_service.get_filtered_recipient_emails(None, "all") == [
        "admin@example.com",
        "teacher@example.com",
    ]

    assert recipient_service.get_filtered_recipient_emails(None, "department:science") == ["teacher@example.com"]

    assert recipient_service.get_filtered_recipient_phones(None, "all") == ["111", "222"]
    assert recipient_service.get_filtered_recipient_phones(None, "department:science") == ["222"]


def test_auth_password_validation_accepts_strong_password_and_rejects_weak(monkeypatch):
    monkeypatch.setattr(auth_service, "RELAX_PASSWORD_RULES", False)
    monkeypatch.setattr(auth_service, "ENVIRONMENT", "production")

    auth_service.validate_password(
        "StrongPass1!",
        username="admin",
        email="admin@example.com",
    )

    weak_cases = [
        "short1!A",
        "lowercase1!",
        "UPPERCASE1!",
        "NoNumber!",
        "NoSpecial1",
        "password123!",
        "SolarAdmin1!",
    ]

    for password in weak_cases:
        try:
            auth_service.validate_password(
                password,
                username="solar",
                email="solar@example.com",
            )
        except ValueError:
            pass
        else:
            raise AssertionError(f"Expected password to be rejected: {password}")


def test_password_reset_token_allows_one_password_change(monkeypatch):
    engine = create_engine(
        "sqlite:///:memory:",
        connect_args={"check_same_thread": False},
    )
    TestingSession = sessionmaker(autocommit=False, autoflush=False, bind=engine)
    Base.metadata.create_all(bind=engine)

    monkeypatch.setattr(auth_service, "ENVIRONMENT", "test")
    monkeypatch.setattr(auth_service, "FRONTEND_URL", "http://localhost:3000")
    sent = {}

    def fake_send_password_reset_email(to_email, reset_url, expires_minutes):
        sent.update({"to_email": to_email, "reset_url": reset_url})
        return {"ok": True}

    monkeypatch.setattr(auth_service, "send_password_reset_email", fake_send_password_reset_email)

    db = TestingSession()

    try:
        auth_service.create_user(
            db,
            username="solar",
            email="solar@example.com",
            password="StrongPass1!",
        )

        response = auth_service.request_password_reset(db, "SOLAR@example.com")
        token = parse_qs(urlparse(sent["reset_url"]).query)["reset_token"][0]

        assert "dev_reset_token" not in response

        auth_service.reset_password_with_token(
            db,
            token=token,
            new_password="NewStrongPass1!",
            confirm_password="NewStrongPass1!",
        )

        with pytest.raises(ValueError):
            auth_service.authenticate_user(db, "solar", "StrongPass1!")

        assert auth_service.authenticate_user(db, "solar", "NewStrongPass1!").username == "solar"

        with pytest.raises(ValueError, match="Invalid or expired reset token"):
            auth_service.reset_password_with_token(
                db,
                token=token,
                new_password="AnotherStrong1!",
                confirm_password="AnotherStrong1!",
            )
    finally:
        db.close()


def test_password_reset_can_set_password_for_google_account(monkeypatch):
    engine = create_engine(
        "sqlite:///:memory:",
        connect_args={"check_same_thread": False},
    )
    TestingSession = sessionmaker(autocommit=False, autoflush=False, bind=engine)
    Base.metadata.create_all(bind=engine)

    monkeypatch.setattr(auth_service, "FRONTEND_URL", "http://localhost:3000")
    sent = {}

    def fake_send_password_reset_email(to_email, reset_url, expires_minutes):
        sent.update({"to_email": to_email, "reset_url": reset_url})
        return {"ok": True}

    monkeypatch.setattr(auth_service, "send_password_reset_email", fake_send_password_reset_email)

    db = TestingSession()

    try:
        db.add(
            Admin(
                username="googleuser",
                email="google@example.com",
                password=auth_service.make_unusable_password(),
                google_sub="google-sub-1",
                role="viewer",
            )
        )
        db.commit()

        response = auth_service.request_password_reset(db, "google@example.com")
        token = parse_qs(urlparse(sent["reset_url"]).query)["reset_token"][0]

        assert "dev_reset_token" not in response

        auth_service.reset_password_with_token(
            db,
            token=token,
            new_password="SecureAccess1!",
            confirm_password="SecureAccess1!",
        )

        user = auth_service.authenticate_user(db, "googleuser", "SecureAccess1!")

        assert user.google_sub == "google-sub-1"
    finally:
        db.close()

def test_update_sms_status_allows_pending_to_failed():
    message = SimpleNamespace(status="pending", updated_at=None)

    class FakeQuery:
        def filter(self, *args, **kwargs):
            return self

        def first(self):
            return message

    class FakeDb:
        flushed = False

        def query(self, model):
            return FakeQuery()

        def flush(self):
            self.flushed = True

    db = FakeDb()

    assert HistoryService.update_sms_status(db, "msg-1", "failed") is True
    assert message.status == "failed"
    assert db.flushed is True


def test_update_sms_status_prevents_failed_callback_overwriting_delivered():
    message = SimpleNamespace(status="delivered", updated_at=None)

    class FakeQuery:
        def filter(self, *args, **kwargs):
            return self

        def first(self):
            return message

    class FakeDb:
        flushed = False

        def query(self, model):
            return FakeQuery()

        def flush(self):
            self.flushed = True

    db = FakeDb()

    assert HistoryService.update_sms_status(db, "msg-1", "failed") is True
    assert message.status == "delivered"
    assert db.flushed is True


def test_update_sms_status_repairs_timeout_failure_with_late_delivered_callback():
    message = SimpleNamespace(status="failed", updated_at=None)

    class FakeQuery:
        def filter(self, *args, **kwargs):
            return self

        def first(self):
            return message

    class FakeDb:
        flushed = False

        def query(self, model):
            return FakeQuery()

        def flush(self):
            self.flushed = True

    db = FakeDb()

    assert HistoryService.update_sms_status(db, "msg-1", "delivered") is True
    assert message.status == "delivered"
    assert db.flushed is True

def test_update_sms_status_refreshes_duplicate_callback_without_changing_status():
    message = SimpleNamespace(status="delivered", updated_at=None)

    class FakeQuery:
        def filter(self, *args, **kwargs):
            return self

        def first(self):
            return message

    class FakeDb:
        flushed = False

        def query(self, model):
            return FakeQuery()

        def flush(self):
            self.flushed = True

    db = FakeDb()

    assert HistoryService.update_sms_status(db, "msg-1", "delivered") is True
    assert message.status == "delivered"
    assert message.updated_at is not None
    assert db.flushed is True