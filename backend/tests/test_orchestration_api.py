import uuid

from fastapi.testclient import TestClient

from backend.api.main import app
from backend.api import orchestration as orch
from backend.config import AI_MAX_TRANSLATION_BODY_LENGTH


def _clear_rate_limit_state():
    current = app.middleware_stack
    while hasattr(current, "app"):
        if hasattr(current, "requests"):
            current.requests.clear()
            return
        current = current.app
    if hasattr(current, "requests"):
        current.requests.clear()


def test_api_translate_rejects_too_many_languages():
    _clear_rate_limit_state()
    client = TestClient(app)

    payload = {
        "conversation_id": None,
        "correlation_id": "corr-too-many",
        "subject": "Alert",
        "body": "This is a test.",
        "languages": ["vi", "cn", "ko", "es", "fr", "de"],
    }

    response = client.post("/api/orchestrate/translate", json=payload)

    assert response.status_code == 400
    assert "Too many translation languages" in response.json()["detail"]


def test_api_translate_rejects_long_body():
    _clear_rate_limit_state()
    client = TestClient(app)

    payload = {
        "conversation_id": None,
        "correlation_id": "corr-long-body",
        "subject": "Alert",
        "body": "x" * (AI_MAX_TRANSLATION_BODY_LENGTH + 1),
        "languages": ["vi"],
    }

    response = client.post("/api/orchestrate/translate", json=payload)

    assert response.status_code == 400
    assert "Translation body is too long" in response.json()["detail"]


def test_api_translate_hides_internal_exception_details(monkeypatch):
    _clear_rate_limit_state()
    client = TestClient(app, raise_server_exceptions=False)

    def fail_translation(**kwargs):
        raise RuntimeError("provider failed with SECRET_API_KEY=abc123")

    monkeypatch.setattr(orch, "translate_alert_workflow", fail_translation)

    payload = {
        "conversation_id": None,
        "correlation_id": "corr-secret-leak",
        "subject": "Alert",
        "body": "This is a test.",
        "languages": ["vi"],
    }

    response = client.post("/api/orchestrate/translate", json=payload)

    assert response.status_code == 500
    assert response.json()["detail"] == (
        "Translation failed due to an internal service error. "
        "Please retry or contact support if the issue persists."
    )
    assert "SECRET_API_KEY" not in response.text


def test_api_draft_rate_limit_applies(monkeypatch):
    _clear_rate_limit_state()
    client = TestClient(app, raise_server_exceptions=False)

    class FakeGraph:
        def invoke(self, state, config=None):
            return {
                "severity": "Medium",
                "subject": "Test Alert",
                "body": "Test body",
                "draft_status": "success",
                "receiver_count": 1,
                "planned_platforms": ["email"],
                "monitor": {"metrics": {}},
            }

    monkeypatch.setattr(orch, "build_drafting_graph", lambda: FakeGraph())
    monkeypatch.setattr(orch, "_resolve_scoped_emails", lambda db, scope: ["a@example.com"])
    monkeypatch.setattr(orch, "get_template", lambda incident_type: "Template content")
    monkeypatch.setattr(orch, "build_diff", lambda template, body: {"added": [], "removed": []})
    monkeypatch.setattr(orch, "save_audit_log", lambda *args, **kwargs: None)
    test_conversation_id = uuid.uuid4()

    monkeypatch.setattr(
        orch.HistoryService,
        "create_conversation",
        staticmethod(lambda db: test_conversation_id),
    )
    monkeypatch.setattr(orch.HistoryService, "save_user_message", staticmethod(lambda *args, **kwargs: None))
    monkeypatch.setattr(orch.HistoryService, "save_draft", staticmethod(lambda *args, **kwargs: None))

    payload = {
        "details": "Test incident details.",
        "incident_type": "General Urgent Notice",
        "languages": ["vi"],
        "recipient_scope": "all",
    }

    first = client.post("/api/orchestrate/draft", json=payload)
    second = client.post("/api/orchestrate/draft", json=payload)
    third = client.post("/api/orchestrate/draft", json=payload)

    assert first.status_code == 200
    assert second.status_code == 200
    assert third.status_code == 429
    assert "Too many orchestration requests" in third.json()["detail"]
