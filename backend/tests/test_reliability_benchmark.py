from fastapi import FastAPI
from fastapi.testclient import TestClient

from backend.agents import monitor_agent
from backend.graphs import dispatch_graph as dg
from backend.infrastructure.rate_limiter import RateLimitMiddleware
from backend.services.metrics_service import compute_advanced_metrics, compute_metrics
from backend.services.monitor_summary_service import build_monitor_summary


def _send_logs(correlation_id="corr-rel-1"):
    return [
        {
            "event_type": "draft_started",
            "status": "success",
            "metadata": {},
            "created_at": "2026-01-01T00:00:00+00:00",
            "correlation_id": correlation_id,
        },
        {
            "event_type": "draft_generated",
            "status": "success",
            "metadata": {"severity": "High"},
            "created_at": "2026-01-01T00:00:02+00:00",
            "correlation_id": correlation_id,
        },
        {
            "event_type": "translation_completed",
            "status": "success",
            "metadata": {"confidence": 0.92, "numeric_mismatches": {}},
            "created_at": "2026-01-01T00:00:05+00:00",
            "correlation_id": correlation_id,
        },
        {
            "event_type": "send_attempt",
            "status": "pending",
            "metadata": {"channel": "email"},
            "created_at": "2026-01-01T00:00:06+00:00",
            "correlation_id": correlation_id,
        },
        {
            "event_type": "send_status",
            "status": "failed",
            "metadata": {
                "channel": "email",
                "results": [
                    {"recipient": "a@example.com", "status": "failed"},
                    {"recipient": "b@example.com", "status": "sent"},
                ],
            },
            "created_at": "2026-01-01T00:00:08+00:00",
            "correlation_id": correlation_id,
        },
        {
            "event_type": "send_attempt",
            "status": "pending",
            "metadata": {"channel": "email"},
            "created_at": "2026-01-01T00:00:09+00:00",
            "correlation_id": correlation_id,
        },
        {
            "event_type": "send_status",
            "status": "success",
            "metadata": {
                "channel": "email",
                "results": [{"recipient": "a@example.com", "status": "sent"}],
            },
            "created_at": "2026-01-01T00:00:11+00:00",
            "correlation_id": correlation_id,
        },
        {
            "event_type": "send_attempt",
            "status": "pending",
            "metadata": {"channel": "telegram"},
            "created_at": "2026-01-01T00:00:12+00:00",
            "correlation_id": correlation_id,
        },
        {
            "event_type": "send_status",
            "status": "success",
            "metadata": {
                "channel": "telegram",
                "results": [{"recipient": "school-chat", "status": "sent"}],
            },
            "created_at": "2026-01-01T00:00:14+00:00",
            "correlation_id": correlation_id,
        },
    ]


def test_reliability_01_provider_failure_is_visible_to_monitor():
    result = monitor_agent.run_monitor_agent(
        logs=[],
        current_delivery={
            "ok": False,
            "results": {
                "email": {
                    "ok": False,
                    "error": "SendGrid unavailable",
                    "results": [
                        {"recipient": "a@example.com", "status": "failed"},
                    ],
                }
            },
        },
        planned_platforms=["email"],
    )

    assert any(issue["type"] == "delivery_failure" for issue in result["issues"])
    assert any(action["action"] == "retry_send" for action in result["actions"])
    assert any(action["action"] == "fallback_send" for action in result["actions"])


def test_reliability_02_retry_targets_failed_recipients_only(monkeypatch):
    monkeypatch.setattr(dg, "DISPATCH_MAX_RETRIES", 2)
    state = {
        "recipients": {"email": ["a@example.com", "b@example.com"]},
        "retry_counts": {},
        "monitor": {
            "actions": [
                {
                    "action": "retry_send",
                    "target": "email",
                    "data": {"recipients": ["a@example.com"]},
                }
            ]
        },
    }

    update = dg.retry_send_node(state)

    assert update["platforms"] == ["email"]
    assert update["recipients"]["email"] == ["a@example.com"]
    assert update["retry_counts"]["email"] == 1


def test_reliability_03_retry_limit_stops_repeated_send(monkeypatch):
    monkeypatch.setattr(dg, "DISPATCH_MAX_RETRIES", 1)

    assert dg.retry_available(
        {
            "retry_counts": {"email": 1},
            "monitor": {
                "actions": [{"action": "retry_send", "target": "email", "data": {}}]
            },
        }
    ) is False


def test_reliability_04_fallback_selects_next_available_channel(monkeypatch):
    monkeypatch.setattr(dg, "DISPATCH_PRIORITY", ["email", "sms", "telegram"])
    state = {
        "recipients": {
            "email": ["a@example.com"],
            "sms": [],
            "telegram": ["school-chat"],
        },
        "planned_platforms": ["email"],
        "delivery_attempts": [{"results": {"email": {"ok": False}}}],
        "fallback_history": [],
    }

    assert dg.fallback_platform_node(state) == {
        "platforms": ["telegram"],
        "fallback_history": ["telegram"],
    }


def test_reliability_05_dispatch_graph_runs_fallback_after_primary_failure(monkeypatch):
    calls = []

    class FakeDistributor:
        def send(self, **kwargs):
            platform = kwargs["platforms"][0]
            calls.append(platform)

            if platform == "email":
                return {
                    "ok": False,
                    "results": {
                        "email": {
                            "ok": False,
                            "results": [{"recipient": "a@example.com", "status": "failed"}],
                        }
                    },
                }

            return {
                "ok": True,
                "results": {
                    "telegram": {
                        "ok": True,
                        "results": [{"recipient": "school-chat", "status": "sent"}],
                    }
                },
            }

    def fake_monitoring_workflow(correlation_id, current_delivery=None, planned_platforms=None):
        if current_delivery and current_delivery["results"].get("email"):
            return {
                "issues": [{"type": "delivery_failure", "channel": "email"}],
                "actions": [
                    {
                        "action": "fallback_send",
                        "target": "email",
                        "data": {"recipients": ["a@example.com"]},
                    }
                ],
                "metrics": {},
            }

        return {"issues": [], "actions": [], "metrics": {}}

    monkeypatch.setattr(dg, "get_distributor_agent", lambda: FakeDistributor())
    monkeypatch.setattr(dg, "run_monitoring_workflow", fake_monitoring_workflow)
    monkeypatch.setattr(dg, "DISPATCH_PRIORITY", ["email", "telegram"])

    result = dg.build_dispatch_graph().invoke(
        {
            "subject": "Alert",
            "body": "Body",
            "severity": "High",
            "translations": {},
            "platforms": ["email"],
            "planned_platforms": ["email"],
            "recipients": {
                "email": ["a@example.com"],
                "telegram": ["school-chat"],
            },
            "correlation_id": "corr-fallback",
            "retry_counts": {},
            "fallback_history": [],
            "delivery_attempts": [],
        }
    )

    assert calls == ["email", "telegram"]
    assert result["fallback_history"] == ["telegram"]
    assert len(result["delivery_attempts"]) == 2
    assert result["last_delivery"]["results"]["telegram"]["ok"] is True


def test_reliability_06_metrics_track_retry_fallback_and_coverage():
    metrics = compute_metrics(_send_logs())

    assert metrics["retry_count"] == 1
    assert metrics["fallback_used"] is False
    assert metrics["delivery_coverage"] == 100.0
    assert metrics["final_status"] == "success"
    assert metrics["dispatch_latency"] == 5


def test_reliability_07_monitor_summary_reports_success_rates_and_latency():
    logs = _send_logs("corr-fast") + [
        {
            **row,
            "correlation_id": "corr-slower",
            "created_at": row["created_at"].replace("00:00:", "00:01:"),
        }
        for row in _send_logs("corr-fast")
    ]

    summary = build_monitor_summary(logs)

    assert summary["summary"]["total_incidents"] == 2
    assert summary["summary"]["delivery_coverage"] == 100.0
    assert summary["advanced"]["p50_latency"] is not None
    assert summary["advanced"]["p95_latency"] is not None
    assert summary["advanced"]["p95_latency"] < 120
    assert summary["summary"]["avg_retry"] == 1
    assert summary["summary"]["fallback_rate"] == 0.0


def test_reliability_08_stuck_workflow_detection():
    result = compute_advanced_metrics(
        [
            {
                "event_type": "draft_generated",
                "status": "success",
                "metadata": {},
                "created_at": "2020-01-01T00:00:00+00:00",
                "correlation_id": "stuck-corr",
            }
        ]
    )

    assert result["stuck_incidents"] == 1
    assert result["stuck_rate"] == 100.0


def test_reliability_09_send_rate_limit_blocks_repeated_dispatch_requests():
    app = FastAPI()

    @app.post("/api/orchestrate/send")
    def send():
        return {"ok": True}

    app.add_middleware(RateLimitMiddleware)
    client = TestClient(app, raise_server_exceptions=False)

    for _ in range(5):
        assert client.post("/api/orchestrate/send").status_code == 200

    response = client.post("/api/orchestrate/send")

    assert response.status_code == 429
    assert response.json()["detail"].startswith("Too many send requests.")
