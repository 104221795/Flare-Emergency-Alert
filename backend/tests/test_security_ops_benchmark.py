import importlib
from pathlib import Path
import re

import pytest
from fastapi import FastAPI, HTTPException
from fastapi.testclient import TestClient

from backend.api import admin_management, monitor as monitor_api
from backend.api.main import app
from backend.config import (
    CORS_ALLOWED_ORIGINS,
    JWT_SECRET_KEY,
    RATE_LIMIT_BACKEND,
    ROLES,
)
from backend.infrastructure.rate_limiter import RateLimitMiddleware
from backend.models.admin import Admin
from backend.services import auth_service


ROOT = Path(__file__).resolve().parents[2]

SENSITIVE_ENDPOINTS = [
    ("GET", "/api/recipients"),
    ("GET", "/api/admins"),
    ("POST", "/api/orchestrate/draft"),
    ("POST", "/api/orchestrate/translate"),
    ("POST", "/api/orchestrate/send"),
    ("POST", "/api/test/email"),
    ("POST", "/api/send-sms"),
    ("GET", "/api/monitor/summary"),
    ("GET", "/api/audit/logs"),
]


def _reject_user():
    raise HTTPException(status_code=401, detail="Missing bearer token")


def _request(client, method, path):
    payload = {
        "details": "Weather update",
        "incident_type": "General Urgent Notice",
        "languages": ["vi"],
        "correlation_id": "corr-security",
        "subject": "Alert",
        "body": "Body",
        "message": "Body",
        "severity": "Low",
        "planned_platforms": ["email"],
        "recipient_scope": "all",
        "to": ["+15551234567"],
    }

    if method == "GET":
        return client.get(path)

    return client.post(path, json=payload)


def test_security_01_sensitive_endpoints_reject_unauthenticated_requests():
    app.dependency_overrides[auth_service.get_current_user] = _reject_user

    try:
        client = TestClient(app, raise_server_exceptions=False)
        results = {
            path: _request(client, method, path).status_code
            for method, path in SENSITIVE_ENDPOINTS
        }
    finally:
        app.dependency_overrides.clear()

    assert results
    assert all(status == 401 for status in results.values())


def test_security_02_rbac_blocks_viewer_from_operator_and_admin_actions():
    viewer = Admin(
        id=2,
        username="viewer",
        email="viewer@example.com",
        role=ROLES["VIEWER"],
    )

    with pytest.raises(HTTPException) as operator_exc:
        auth_service.require_operator_or_admin_dep(current_user=viewer)

    with pytest.raises(HTTPException) as admin_exc:
        auth_service.require_super_admin_dep(current_user=viewer)

    assert operator_exc.value.status_code == 403
    assert admin_exc.value.status_code == 403


def test_security_03_rbac_allows_operator_but_not_super_admin_actions():
    operator = Admin(
        id=3,
        username="operator",
        email="operator@example.com",
        role=ROLES["OPERATOR"],
    )

    assert auth_service.require_operator_or_admin_dep(current_user=operator) is operator

    with pytest.raises(HTTPException) as exc:
        auth_service.require_super_admin_dep(current_user=operator)

    assert exc.value.status_code == 403


def test_security_04_last_super_admin_cannot_be_removed():
    target = Admin(
        id=10,
        username="root",
        email="root@example.com",
        role=ROLES["SUPER_ADMIN"],
    )
    actor = Admin(
        id=99,
        username="owner",
        email="owner@example.com",
        role=ROLES["SUPER_ADMIN"],
    )

    class FakeQuery:
        def __init__(self, row):
            self.row = row

        def filter(self, *args, **kwargs):
            return self

        def first(self):
            return self.row

        def with_for_update(self):
            return self

        def all(self):
            return [self.row]

    class FakeDB:
        def query(self, model):
            return FakeQuery(target)

    with pytest.raises(HTTPException) as exc:
        admin_management.update_admin_role(
            admin_id=target.id,
            role=ROLES["OPERATOR"],
            db=FakeDB(),
            current_user=actor,
        )

    assert exc.value.status_code == 400
    assert exc.value.detail == "You cannot remove the last Super Admin"


def test_security_05_validation_errors_do_not_expose_stack_traces_or_secrets():
    client = TestClient(app, raise_server_exceptions=False)

    response = client.post("/auth/login", json={"username": "solar"})

    assert response.status_code == 400
    text = response.text.lower()
    assert "traceback" not in text
    assert "sqlalchemy" not in text
    assert "secret" not in text
    assert response.json()["detail"]["code"] == "VALIDATION_ERROR"


def test_security_06_monitor_summary_redacts_pii_from_recent_logs(monkeypatch):
    monkeypatch.setattr(
        monitor_api,
        "get_logs",
        lambda: [
            {
                "event_type": "send_status",
                "status": "success",
                "created_at": "2026-05-14T09:00:00+00:00",
                "metadata": {
                    "details": "Sent to parent@example.com and +1 555 123 4567",
                    "channel": "email",
                    "results": [
                        {
                            "recipient": "parent@example.com",
                            "status": "sent",
                        }
                    ],
                },
                "actor": "operator",
            }
        ],
    )
    monkeypatch.setattr(
        monitor_api,
        "build_monitor_summary",
        lambda logs: {"summary": {"total_incidents": 1}},
    )

    result = monitor_api.get_monitor_summary()
    serialized = str(result)

    assert "parent@example.com" not in serialized
    assert "+1 555 123 4567" not in serialized


def test_security_07_audit_logs_redact_pii(monkeypatch):
    monkeypatch.setattr(
        monitor_api,
        "get_filtered_logs",
        lambda event_types=None, limit=100: [
            {
                "event_type": "admin_role_update",
                "status": "success",
                "metadata": {
                    "target_email": "teacher@example.com",
                    "details": "Changed teacher@example.com role. Phone +1 555 123 4567",
                },
            },
            {
                "event_type": "create_recipient",
                "status": "success",
                "metadata": {
                    "email": "parent@example.com",
                    "phone": "+1 555 987 6543",
                },
            },
        ],
    )

    result = monitor_api.get_audit_logs()
    serialized = str(result)

    assert "teacher@example.com" not in serialized
    assert "parent@example.com" not in serialized
    assert "+1 555 123 4567" not in serialized
    assert "+1 555 987 6543" not in serialized
    assert "[REDACTED_EMAIL]" in serialized
    assert "[REDACTED_PHONE]" in serialized


def test_security_08_rate_limit_backend_configuration_is_known_and_enforced():
    assert RATE_LIMIT_BACKEND in {"memory", "redis"}

    app_for_rate_limit = FastAPI()

    @app_for_rate_limit.get("/api/conversations")
    def conversations():
        return {"ok": True}

    app_for_rate_limit.add_middleware(
        RateLimitMiddleware,
        default_api_max_requests=1,
        default_api_window_seconds=60,
    )
    client = TestClient(app_for_rate_limit, raise_server_exceptions=False)

    assert client.get("/api/conversations").status_code == 200
    assert client.get("/api/conversations").status_code == 429


def test_security_09_cors_and_jwt_configuration_are_not_empty():
    assert CORS_ALLOWED_ORIGINS
    assert all(origin.startswith(("http://", "https://")) for origin in CORS_ALLOWED_ORIGINS)
    assert JWT_SECRET_KEY
    assert len(JWT_SECRET_KEY) >= 16


def test_security_10_no_deprecated_public_zalo_send_endpoint_is_registered():
    route_paths = {
        getattr(route, "path", "")
        for route in app.routes
    }

    assert not [path for path in route_paths if re.search(r"zalo", path, re.I)]


def test_security_11_sms_send_endpoint_is_auth_protected():
    app.dependency_overrides[auth_service.get_current_user] = _reject_user

    try:
        client = TestClient(app, raise_server_exceptions=False)
        response = client.post(
            "/api/send-sms",
            json={
                "to": ["+15551234567"],
                "subject": "Alert",
                "message": "Body",
                "severity": "Low",
                "correlation_id": "corr-sms",
            },
        )
    finally:
        app.dependency_overrides.clear()

    assert response.status_code == 401