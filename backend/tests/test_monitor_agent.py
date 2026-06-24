from backend.agents import monitor_agent as monitor


def _patch_metrics(monkeypatch):
    monkeypatch.setattr(monitor, "compute_metrics", lambda logs: {})
    monkeypatch.setattr(monitor, "compute_advanced_metrics", lambda logs: {})


def test_monitor_uses_current_delivery_for_multichannel_failures(monkeypatch):
    _patch_metrics(monkeypatch)

    result = monitor.run_monitor_agent(
        logs=[],
        current_delivery={
            "ok": True,
            "results": {
                "email": {
                    "ok": False,
                    "results": [
                        {"recipient": "a@example.com", "status": "failed"},
                        {"recipient": "b@example.com", "status": "sent"},
                    ],
                },
                "telegram": {
                    "ok": True,
                    "results": [
                        {"recipient": "school-chat", "status": "sent"},
                    ],
                },
            },
        },
    )

    assert result["issues"][0]["type"] == "delivery_failure"
    assert result["issues"][0]["channel"] == "email"

    retry_actions = [a for a in result["actions"] if a["action"] == "retry_send"]
    fallback_actions = [a for a in result["actions"] if a["action"] == "fallback_send"]

    assert retry_actions == [
        {
            "action": "retry_send",
            "target": "email",
            "data": {"recipients": ["a@example.com"]},
        }
    ]
    assert fallback_actions == [
        {
            "action": "fallback_send",
            "target": "email",
            "data": {"recipients": ["a@example.com"]},
        }
    ]


def test_monitor_does_not_flag_successful_current_delivery(monkeypatch):
    _patch_metrics(monkeypatch)

    result = monitor.run_monitor_agent(
        logs=[],
        current_delivery={
            "ok": True,
            "results": {
                "email": {
                    "ok": True,
                    "results": [
                        {"recipient": "a@example.com", "status": "sent"},
                    ],
                },
            },
        },
    )

    assert not [a for a in result["actions"] if a["action"] in {"retry_send", "fallback_send"}]
    assert not [i for i in result["issues"] if i.get("type") == "delivery_failure"]


def test_monitor_surfaces_draft_fallback_to_hitl(monkeypatch):
    _patch_metrics(monkeypatch)

    result = monitor.run_monitor_agent([
        {
            "event_type": "draft_generated",
            "status": "fallback",
            "metadata": {},
            "created_at": "2026-01-01T00:00:00",
        }
    ])

    assert any(issue["type"] == "draft_fallback_used" for issue in result["issues"])
    assert any(action["action"] == "review_draft" for action in result["actions"])
