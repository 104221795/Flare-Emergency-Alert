import uuid

from fastapi.testclient import TestClient

from backend.api import auth as auth_api
from backend.api import dispatch_testing
from backend.api import monitor as monitor_api
from backend.api import orchestration as orch
from backend.api.main import app


BENCH_CONVERSATION_ID = uuid.uuid4()


def _clear_rate_limit_state():
    current = app.middleware_stack

    while hasattr(current, "app"):
        if hasattr(current, "requests"):
            current.requests.clear()
            return

        current = current.app

    if hasattr(current, "requests"):
        current.requests.clear()


def _client():
    _clear_rate_limit_state()
    return TestClient(app, raise_server_exceptions=False)


def _mock_draft_dependencies(monkeypatch):
    class FakeDraftGraph:
        def invoke(self, state, config=None):
            return {
                "severity": "Medium",
                "subject": "Weather Alert",
                "body": "Heavy rain is expected near campus. Please follow staff instructions.",
                "draft_status": "success",
                "drafter_attempts": 1,
                "planned_platforms": ["email"],
                "monitor": {
                    "actions": [],
                    "metrics": {
                        "workflow_stage": "draft_ready",
                    },
                },
            }

    monkeypatch.setattr(orch, "build_drafting_graph", lambda: FakeDraftGraph())
    monkeypatch.setattr(orch, "_resolve_scoped_emails", lambda db, scope: ["parent@example.com"])
    monkeypatch.setattr(orch, "_resolve_available_platforms", lambda db: ["email"])
    monkeypatch.setattr(orch, "get_template", lambda incident_type: "Template weather notice.")
    monkeypatch.setattr(orch, "build_diff", lambda template, body: {"added": [], "removed": [], "drift_level": "low"})
    monkeypatch.setattr(orch, "save_audit_log", lambda *args, **kwargs: None)
    monkeypatch.setattr(orch.HistoryService, "create_conversation", staticmethod(lambda db: BENCH_CONVERSATION_ID))
    monkeypatch.setattr(orch.HistoryService, "save_user_message", staticmethod(lambda *args, **kwargs: None))
    monkeypatch.setattr(orch.HistoryService, "save_draft", staticmethod(lambda *args, **kwargs: None))


def _draft_payload():
    return {
        "details": "Heavy rain and localized flooding are expected near the school entrance.",
        "incident_type": "Weather / Flooding",
        "languages": ["vi"],
        "recipient_scope": "all",
    }


def test_benchmark_01_auth_signup_and_login_success(monkeypatch):
    monkeypatch.setattr(auth_api, "is_email_allowed", lambda email: True)
    client = _client()
    suffix = uuid.uuid4().hex[:8]
    username = f"bench{suffix}"
    email = f"bench{suffix}@example.com"
    password = "StrongPass1!"

    signup = client.post(
        "/auth/signup",
        json={
            "username": username,
            "email": email,
            "password": password,
            "confirm_password": password,
        },
    )
    login = client.post(
        "/auth/login",
        json={
            "username": username,
            "password": password,
        },
    )

    assert signup.status_code == 200
    assert login.status_code == 200
    assert login.json()["access_token"]
    assert login.json()["token_type"] == "bearer"


def test_benchmark_02_create_alert_draft_success(monkeypatch):
    _mock_draft_dependencies(monkeypatch)
    client = _client()

    response = client.post("/api/orchestrate/draft", json=_draft_payload())
    data = response.json()

    assert response.status_code == 200
    assert data["conversation_id"] == str(BENCH_CONVERSATION_ID)
    assert data["correlation_id"]
    assert data["draft_status"] == "success"
    assert data["subject"] == "Weather Alert"
    assert data["planned_platforms"] == ["email"]
    assert data["dispatch_estimate"]["total_recipients"] == 1


def test_benchmark_03_create_alert_rejects_missing_details(monkeypatch):
    _mock_draft_dependencies(monkeypatch)
    client = _client()
    payload = _draft_payload()
    payload["details"] = ""

    response = client.post("/api/orchestrate/draft", json=payload)

    assert response.status_code == 400
    assert "incident details" in response.text


def test_benchmark_04_translate_after_draft_success(monkeypatch):
    monkeypatch.setattr(
        orch,
        "translate_alert_workflow",
        lambda **kwargs: {
            "status": "success",
            "translations": {
                "vi": {
                    "subject": "Canh bao thoi tiet",
                    "body": "Du kien mua lon gan cong truong.",
                }
            },
            "confidence_score": 0.93,
            "similarity_scores": {"vi": 0.91},
            "numeric_mismatches": {"vi": []},
            "failed_languages": [],
            "monitor": {
                "actions": [],
                "metrics": {
                    "workflow_stage": "translation_ready",
                },
            },
        },
    )
    monkeypatch.setattr(orch, "save_audit_log", lambda *args, **kwargs: None)
    monkeypatch.setattr(orch.HistoryService, "save_translation", staticmethod(lambda *args, **kwargs: None))
    client = _client()

    response = client.post(
        "/api/orchestrate/translate",
        json={
            "conversation_id": str(BENCH_CONVERSATION_ID),
            "correlation_id": "corr-translate",
            "subject": "Weather Alert",
            "body": "Heavy rain is expected near campus.",
            "languages": ["vi"],
        },
    )
    data = response.json()

    assert response.status_code == 200
    assert data["translation_status"] == "success"
    assert data["confidence_score"] >= 0.85
    assert data["needs_translation_review"] is False
    assert "vi" in data["translations"]


def test_benchmark_05_dispatch_dry_run_email_success(monkeypatch):
    class FakeDistributor:
        def send(self, **kwargs):
            return {
                "ok": True,
                "results": {
                    "email": {
                        "ok": True,
                        "results": [
                            {
                                "recipient": "test-parent@example.com",
                                "status": "sent",
                            }
                        ],
                    }
                },
            }

    monkeypatch.setattr(dispatch_testing, "get_distributor_agent", lambda: FakeDistributor())
    client = _client()

    response = client.post(
        "/api/test/email",
        json={
            "to": ["test-parent@example.com"],
            "subject": "Weather Alert",
            "message": "Heavy rain is expected near campus.",
            "translations": {},
            "severity": "Medium",
            "correlation_id": "corr-dry-run",
        },
    )
    data = response.json()

    assert response.status_code == 200
    assert data["ok"] is True
    assert data["results"][0]["status"] == "sent"


def test_benchmark_06_monitor_empty_state_success(monkeypatch):
    monkeypatch.setattr(monitor_api, "get_logs", lambda: [])
    client = _client()

    response = client.get("/api/monitor/summary")
    data = response.json()

    assert response.status_code == 200
    assert data["recent_logs"] == []


def test_benchmark_07_monitor_updates_after_dispatch_log(monkeypatch):
    monkeypatch.setattr(
        monitor_api,
        "get_logs",
        lambda: [
                {
                    "created_at": "2026-05-14T09:00:00+00:00",
                    "correlation_id": "corr-monitor",
                    "event_type": "send_status",
                    "status": "success",
                    "actor": "operator",
                    "metadata": {
                        "details": "Email dry run completed",
                        "channel": "email",
                        "results": [
                            {
                                "recipient": "parent@example.com",
                                "status": "sent",
                            }
                        ],
                    },
                }
        ],
    )
    client = _client()

    response = client.get("/api/monitor/summary")
    data = response.json()

    assert response.status_code == 200
    assert data["recent_logs"][0]["event"] == "send_status"
    assert data["recent_logs"][0]["status"] == "success"


def test_benchmark_08_full_functional_path_success(monkeypatch):
    _mock_draft_dependencies(monkeypatch)

    monkeypatch.setattr(
        orch,
        "translate_alert_workflow",
        lambda **kwargs: {
            "status": "success",
            "translations": {
                "vi": {
                    "subject": "Canh bao thoi tiet",
                    "body": "Du kien mua lon gan cong truong.",
                }
            },
            "confidence_score": 0.94,
            "similarity_scores": {"vi": 0.92},
            "numeric_mismatches": {"vi": []},
            "failed_languages": [],
            "monitor": {"actions": [], "metrics": {"workflow_stage": "translation_ready"}},
        },
    )
    monkeypatch.setattr(orch.HistoryService, "save_translation", staticmethod(lambda *args, **kwargs: None))

    class FakeDistributor:
        def send(self, **kwargs):
            return {
                "ok": True,
                "results": {
                    "email": {
                        "ok": True,
                        "results": [{"recipient": "test-parent@example.com", "status": "sent"}],
                    }
                },
            }

    monkeypatch.setattr(dispatch_testing, "get_distributor_agent", lambda: FakeDistributor())
    monkeypatch.setattr(
        monitor_api,
        "get_logs",
        lambda: [
                {
                    "created_at": "2026-05-14T09:00:00+00:00",
                    "correlation_id": "corr-full-path",
                    "event_type": "send_status",
                    "status": "success",
                    "actor": "operator",
                    "metadata": {
                        "details": "Functional benchmark dispatch dry run",
                        "channel": "email",
                        "results": [{"recipient": "test-parent@example.com", "status": "sent"}],
                    },
                }
            ],
        )

    client = _client()

    draft = client.post("/api/orchestrate/draft", json=_draft_payload())
    assert draft.status_code == 200
    draft_data = draft.json()

    translation = client.post(
        "/api/orchestrate/translate",
        json={
            "conversation_id": draft_data["conversation_id"],
            "correlation_id": draft_data["correlation_id"],
            "subject": draft_data["subject"],
            "body": draft_data["body"],
            "languages": ["vi"],
        },
    )
    assert translation.status_code == 200

    dry_run = client.post(
        "/api/test/email",
        json={
            "to": ["test-parent@example.com"],
            "subject": draft_data["subject"],
            "message": draft_data["body"],
            "translations": translation.json()["translations"],
            "severity": draft_data["severity"],
            "correlation_id": draft_data["correlation_id"],
        },
    )
    assert dry_run.status_code == 200
    assert dry_run.json()["ok"] is True

    monitor = client.get("/api/monitor/summary")
    assert monitor.status_code == 200
    assert monitor.json()["recent_logs"][0]["event"] == "send_status"
