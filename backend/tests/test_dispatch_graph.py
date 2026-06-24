from backend.graphs import dispatch_graph as dg


def test_retry_send_node_retries_all_failed_channels(monkeypatch):
    monkeypatch.setattr(dg, "DISPATCH_MAX_RETRIES", 2)

    state = {
        "recipients": {
            "email": ["original@example.com"],
            "telegram": ["school-chat"],
        },
        "retry_counts": {"email": 1},
        "monitor": {
            "actions": [
                {
                    "action": "retry_send",
                    "target": "email",
                    "data": {"recipients": ["failed@example.com"]},
                },
                {
                    "action": "retry_send",
                    "target": "telegram",
                    "data": {"recipients": ["school-chat"]},
                },
            ]
        },
    }

    update = dg.retry_send_node(state)

    assert update["platforms"] == ["email", "telegram"]
    assert update["recipients"]["email"] == ["failed@example.com"]
    assert update["retry_counts"] == {"email": 2, "telegram": 1}


def test_retry_available_respects_per_channel_limit(monkeypatch):
    monkeypatch.setattr(dg, "DISPATCH_MAX_RETRIES", 2)

    assert dg.retry_available({
        "retry_counts": {"email": 2},
        "monitor": {
            "actions": [
                {"action": "retry_send", "target": "email", "data": {}}
            ]
        },
    }) is False

    assert dg.retry_available({
        "retry_counts": {"email": 1},
        "monitor": {
            "actions": [
                {"action": "retry_send", "target": "email", "data": {}}
            ]
        },
    }) is True


def test_next_fallback_skips_attempted_and_missing_recipient_channels(monkeypatch):
    monkeypatch.setattr(dg, "DISPATCH_PRIORITY", ["email", "sms", "telegram"])

    state = {
        "recipients": {
            "email": ["a@example.com"],
            "telegram": ["school-chat"],
        },
        "delivery_attempts": [
            {"results": {"email": {"ok": False}}}
        ],
        "fallback_history": [],
    }

    assert dg._next_fallback_platform(state) == "telegram"


def test_fallback_platform_node_records_history(monkeypatch):
    monkeypatch.setattr(dg, "DISPATCH_PRIORITY", ["email", "sms", "telegram"])

    update = dg.fallback_platform_node({
        "recipients": {"email": ["a@example.com"], "telegram": ["school-chat"]},
        "delivery_attempts": [{"results": {"email": {"ok": False}}}],
        "fallback_history": [],
    })

    assert update == {
        "platforms": ["telegram"],
        "fallback_history": ["telegram"],
    }


def test_route_after_monitor_ends_when_no_retry_or_fallback_available(monkeypatch):
    monkeypatch.setattr(dg, "DISPATCH_MAX_RETRIES", 1)
    monkeypatch.setattr(dg, "DISPATCH_PRIORITY", ["email", "telegram"])

    state = {
        "retry_counts": {"email": 1},
        "monitor": {
            "actions": [
                {"action": "retry_send", "target": "email", "data": {}},
                {"action": "fallback_send", "target": "email", "data": {}},
            ]
        },
        "recipients": {"email": ["a@example.com"]},
        "delivery_attempts": [{"results": {"email": {"ok": False}}}],
        "fallback_history": [],
    }

    assert dg.route_after_monitor(state) == dg.END


def test_monitor_node_passes_last_delivery_to_monitoring_workflow(monkeypatch):
    captured = {}

    def fake_monitoring_workflow(
        correlation_id,
        current_delivery=None,
        planned_platforms=None,
    ):
        captured["correlation_id"] = correlation_id
        captured["current_delivery"] = current_delivery
        captured["planned_platforms"] = planned_platforms
        return {"actions": [], "issues": [], "metrics": {}}

    monkeypatch.setattr(dg, "run_monitoring_workflow", fake_monitoring_workflow)

    state = {
        "correlation_id": "corr-1",
        "last_delivery": {"results": {"email": {"ok": True}}},
        "planned_platforms": ["email", "sms", "telegram"],
    }

    assert dg.monitor_node(state)["monitor"] == {
        "actions": [],
        "issues": [],
        "metrics": {},
    }
    assert captured["correlation_id"] == "corr-1"
    assert captured["planned_platforms"] == ["email", "sms", "telegram"]