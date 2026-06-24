from backend.services.metrics_service import compute_metrics, compute_advanced_metrics
from backend.services.monitor_summary_service import build_monitor_summary


def test_compute_metrics_tracks_retry_fallback_and_final_status():
    logs = [
        {"event_type": "draft_started", "status": "success", "metadata": {}, "created_at": "2026-01-01T00:00:00", "correlation_id": "corr-1"},
        {"event_type": "draft_generated", "status": "success", "metadata": {"severity": "High"}, "created_at": "2026-01-01T00:00:02", "correlation_id": "corr-1"},
        {"event_type": "translation_completed", "status": "success", "metadata": {}, "created_at": "2026-01-01T00:00:05", "correlation_id": "corr-1"},
        {"event_type": "send_attempt", "status": "pending", "metadata": {"channel": "email"}, "created_at": "2026-01-01T00:00:06", "correlation_id": "corr-1"},
        {"event_type": "send_status", "status": "failed", "metadata": {"channel": "email", "results": [{"recipient": "a@example.com", "status": "failed"}]}, "created_at": "2026-01-01T00:00:07", "correlation_id": "corr-1"},
        {"event_type": "send_attempt", "status": "pending", "metadata": {"channel": "email"}, "created_at": "2026-01-01T00:00:08", "correlation_id": "corr-1"},
        {"event_type": "send_status", "status": "success", "metadata": {"channel": "email", "results": [{"recipient": "a@example.com", "status": "sent"}]}, "created_at": "2026-01-01T00:00:09", "correlation_id": "corr-1"},
        {"event_type": "send_status", "status": "success", "metadata": {"channel": "telegram", "results": [{"recipient": "chat", "status": "sent"}]}, "created_at": "2026-01-01T00:00:10", "correlation_id": "corr-1"},
    ]

    metrics = compute_metrics(logs)

    assert metrics["draft_latency"] == 2
    assert metrics["translation_latency"] == 3
    assert metrics["dispatch_latency"] == 3
    assert metrics["retry_count"] == 1
    assert metrics["fallback_used"] is False
    assert metrics["final_status"] == "success"
    assert metrics["success_count"] == 2
    assert metrics["failure_count"] == 0


def test_monitor_summary_builds_channel_and_incident_rows(monkeypatch):
    logs = [
        {"event_type": "draft_generated", "status": "success", "metadata": {"severity": "Critical"}, "created_at": "2026-01-01T00:00:01", "correlation_id": "corr-abc"},
        {"event_type": "send_status", "status": "success", "metadata": {"channel": "email", "results": [{"recipient": "a@example.com", "status": "sent"}]}, "created_at": "2026-01-01T00:00:02", "correlation_id": "corr-abc"},
        {"event_type": "send_status", "status": "failed", "metadata": {"channel": "telegram", "results": [{"recipient": "chat", "status": "failed"}]}, "created_at": "2026-01-01T00:00:03", "correlation_id": "corr-abc"},
    ]

    summary = build_monitor_summary(logs)

    assert summary["summary"]["total_incidents"] == 1
    assert summary["summary"]["successful_sends"] == 1
    assert summary["summary"]["failed_sends"] == 1
    channels = {row["channel"]: row for row in summary["channel_rows"]}
    assert channels["email"]["success"] == 1
    assert channels["telegram"]["failed"] == 1
    assert summary["incident_rows"][0]["severity"] == "Critical"
    assert summary["incident_rows"][0]["state"] == "completed"


def test_compute_advanced_metrics_detects_stuck_incident():
    logs = [
        {"event_type": "draft_generated", "status": "success", "metadata": {}, "created_at": "2020-01-01T00:00:00", "correlation_id": "old-corr"},
    ]

    result = compute_advanced_metrics(logs)

    assert result["stuck_incidents"] == 1
    assert result["stuck_rate"] == 100.0
