from types import SimpleNamespace

import pytest
from fastapi import HTTPException
from fastapi.testclient import TestClient

from backend.api.main import app
from backend.api import auth as auth_api
from backend.api import monitor as monitor_api
from backend.api import recipients as recipients_api
from backend.api import history_actions as history_actions_api
from backend.services import auth_service


def _clear_rate_limit_state():
    current = app.middleware_stack

    while hasattr(current, "app"):
        if hasattr(current, "requests"):
            current.requests.clear()
            return

        current = current.app

    if hasattr(current, "requests"):
        current.requests.clear()


@pytest.mark.anyio
async def test_signup_rejects_password_mismatch():
    req = auth_api.SignupRequest(
        username="solar",
        email="solar@example.com",
        password="StrongPass1!",
        confirm_password="Different1!",
    )

    with pytest.raises(HTTPException) as exc:
        await auth_api.signup(req, db=object())

    assert exc.value.status_code == 400
    assert exc.value.detail == "Passwords do not match"


@pytest.mark.anyio
async def test_signup_calls_create_user_and_returns_public_user(monkeypatch):
    created = SimpleNamespace(id=7, username="solar", email="solar@example.com")
    captured = {}

    def fake_create_user(db, username, email, password):
        captured.update({"db": db, "username": username, "email": email, "password": password})
        return created

    monkeypatch.setattr(auth_api, "create_user", fake_create_user)

    req = auth_api.SignupRequest(
        username="solar",
        email="solar@example.com",
        password="StrongPass1!",
        confirm_password="StrongPass1!",
    )

    result = await auth_api.signup(req, db="db")

    assert result.id == 7
    assert result.username == "solar"
    assert result.email == "solar@example.com"
    assert captured == {
        "db": "db",
        "username": "solar",
        "email": "solar@example.com",
        "password": "StrongPass1!",
    }


@pytest.mark.anyio
async def test_login_rejects_invalid_credentials(monkeypatch):
    def fake_authenticate_user(db, username, password):
        raise ValueError("Invalid username or password")

    monkeypatch.setattr(auth_api, "authenticate_user", fake_authenticate_user)

    req = auth_api.LoginRequest(username="solar", password="badpass1")

    with pytest.raises(HTTPException) as exc:
        await auth_api.login(req, db=object())

    assert exc.value.status_code == 401
    assert exc.value.detail == "Invalid username or password"


@pytest.mark.anyio
async def test_password_reset_request_returns_generic_message(monkeypatch):
    def fake_request_password_reset(db, email):
        assert db == "db"
        assert email == "solar@example.com"
        return {"message": "If an account exists for that email, a reset link has been sent."}

    monkeypatch.setattr(auth_api, "request_password_reset", fake_request_password_reset)

    req = auth_api.PasswordResetRequest(email="solar@example.com")
    result = await auth_api.password_reset_request(req, db="db")

    assert result["message"].startswith("If an account exists")


@pytest.mark.anyio
async def test_password_reset_confirm_rejects_mismatch(monkeypatch):
    def fake_reset_password_with_token(db, token, new_password, confirm_password):
        raise ValueError("Passwords do not match")

    monkeypatch.setattr(auth_api, "reset_password_with_token", fake_reset_password_with_token)

    req = auth_api.PasswordResetConfirmRequest(
        token="abcdefghijklmnopqrstuvwxyz",
        password="StrongPass1!",
        confirm_password="Different1!",
    )

    with pytest.raises(HTTPException) as exc:
        await auth_api.password_reset_confirm(req, db=object())

    assert exc.value.status_code == 400
    assert exc.value.detail == "Passwords do not match"


def test_monitor_summary_normalizes_recent_logs(monkeypatch):
    logs = [
        {
            "event_type": "send_status",
            "status": "success",
            "metadata": {"details": "email sent", "channel": "email", "results": []},
            "correlation_id": "corr-1",
            "created_at": "2026-01-01T00:00:00",
        }
    ]

    monkeypatch.setattr(monitor_api, "get_logs", lambda: logs)
    monkeypatch.setattr(monitor_api, "build_monitor_summary", lambda rows: {"summary": {"total": len(rows)}})

    result = monitor_api.get_monitor_summary()

    assert result["summary"] == {"total": 1}
    assert result["recent_logs"] == [
        {
            "timestamp": "2026-01-01T00:00:00",
            "level": "INFO",
            "event": "send_status",
            "status": "success",
            "details": "email sent",
            "actor": None,
            "admin_id": None,
        }
    ]


def test_audit_logs_endpoint_filters_recipient_management_events(monkeypatch):
    monkeypatch.setattr(
        monitor_api,
        "get_filtered_logs",
        lambda event_types=None, limit=100: [
            {
                "event_type": "toggle_recipient",
                "status": "success",
                "id": 2,
                "created_at": "2026-05-14T09:01:00.654321",
                "metadata": {
                    "details": "Set active=True for 0949740142",
                    "actor": "Admin User",
                },
            },
            {
                "event_type": "create_recipient",
                "status": "success",
                "id": 1,
                "created_at": "2026-05-14T09:00:00.123456",
                "metadata": {
                    "details": "Created Alice with alice@example.com",
                    "actor": "admin@example.com",
                },
            },
        ],
    )

    result = monitor_api.get_audit_logs()

    assert [row["event_type"] for row in result] == [
        "toggle_recipient",
        "create_recipient",
    ]

    assert result[0]["created_at"] == "2026-05-14T09:01:00.654321"
    assert result[0]["timestamp"] == "2026-05-14T09:01:00.654321"
    assert result[1]["created_at"] == "2026-05-14T09:00:00.123456"

    assert result[0]["metadata"]["details"] == "Set active=True for [REDACTED_PHONE]"
    assert result[1]["metadata"]["details"] == "Created Alice with [REDACTED_EMAIL]"


def test_recipient_csv_sanitizes_formula_cells_and_imports(monkeypatch):
    monkeypatch.setattr(recipients_api, "write_audit", lambda *args, **kwargs: None)

    class FakeQuery:
        def filter(self, *args, **kwargs):
            return self

        def first(self):
            return None

    class FakeDb:
        def __init__(self):
            self.added = []
            self.committed = False

        def query(self, model):
            return FakeQuery()

        def add(self, row):
            row.id = len(self.added) + 1
            self.added.append(row)

        def flush(self):
            pass

        def commit(self):
            self.committed = True

    db = FakeDb()
    req = recipients_api.ImportCsvRequest(
        csv_text="name,department,email,phone_number,notes\n=Bad,Science,bad@example.com,123,+note\n,Science,skip@example.com,456,note\n"
    )

    result = recipients_api.import_csv(req, db=db)

    assert result["created"] == 1
    assert result["skipped"] == 1
    assert result["errors"] == []
    assert db.committed is True
    assert db.added[0].name == "'=Bad"
    assert db.added[0].notes == "'+note"


def test_recipient_csv_import_rejects_missing_header():
    req = recipients_api.ImportCsvRequest(csv_text="Alice,alice@example.com,123\n")

    with pytest.raises(HTTPException) as exc:
        recipients_api.import_csv(req, db=object())

    assert exc.value.status_code == 400
    assert exc.value.detail["code"] == "INVALID_CSV_HEADERS"
    assert exc.value.detail["missing_columns"] == [
        "email",
        "name",
        "phone_number",
    ]


def test_recipient_list_requires_authenticated_super_admin():
    def reject_user():
        raise HTTPException(status_code=401, detail="Missing bearer token")

    app.dependency_overrides[auth_service.get_current_user] = reject_user

    try:
        client = TestClient(app)
        response = client.get("/api/recipients")
    finally:
        app.dependency_overrides.clear()

    assert response.status_code == 401
    assert response.json()["detail"] == "Missing bearer token"


def test_documented_health_endpoints_are_available():
    client = TestClient(app)

    root_health = client.get("/health")
    api_health = client.get("/api/health")

    assert root_health.status_code == 200
    assert api_health.status_code == 200
    assert root_health.json() == {"ok": True, "service": "backend"}
    assert api_health.json() == {"ok": True, "service": "backend"}


def test_validation_errors_are_user_friendly_and_do_not_expose_internals():
    client = TestClient(app)

    response = client.post("/auth/login", json={"username": "solar"})

    assert response.status_code == 400

    body = response.json()

    assert body["detail"]["code"] == "VALIDATION_ERROR"
    assert body["detail"]["message"] == "Please check the request data and try again."
    assert body["detail"]["errors"] == [
        {
            "field": "password",
            "message": "Field required",
        }
    ]
    assert "traceback" not in response.text.lower()
    assert "sqlalchemy" not in response.text.lower()


def test_validation_errors_cover_incorrect_data_types():
    _clear_rate_limit_state()
    client = TestClient(app)

    response = client.post(
        "/api/orchestrate/translate",
        json={
            "correlation_id": "corr-bad-type",
            "subject": "Alert",
            "body": "Body",
            "languages": "vi",
        },
    )

    assert response.status_code == 400
    assert response.json()["detail"]["code"] == "VALIDATION_ERROR"
    assert response.json()["detail"]["errors"][0]["field"] == "languages"
    assert "traceback" not in response.text.lower()


def test_unknown_endpoint_returns_404_without_internal_details():
    client = TestClient(app)

    response = client.get("/api/does-not-exist")

    assert response.status_code == 404
    assert response.json()["detail"] == "Not Found"
    assert "traceback" not in response.text.lower()


def test_send_sms_router_is_mounted():
    routes = {
        getattr(route, "path", None)
        for route in app.routes
    }

    assert "/api/send-sms" in routes


def test_history_action_returns_404_when_conversation_missing(monkeypatch):
    monkeypatch.setattr(history_actions_api.HistoryService, "pin_conversation", lambda db, conversation_id, pinned: None)

    with pytest.raises(HTTPException) as exc:
        history_actions_api.pin_conversation("missing-id", db=object())

    assert exc.value.status_code == 404
