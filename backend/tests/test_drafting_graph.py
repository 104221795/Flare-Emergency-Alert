from backend.graphs import drafting_graph as dg


def test_platform_decision_for_critical_uses_email_and_telegram(monkeypatch):
    monkeypatch.setattr(dg, "TELEGRAM_BOT_TOKEN", "token")
    monkeypatch.setattr(dg, "TELEGRAM_CHAT_ID", "school-chat")

    result = dg.platform_decision_node({
        "email_recipient_count": 3,
        "severity": "Critical",
    })

    assert result == {
        "planned_platforms": ["email", "telegram"],
        "fallback_platforms": [],
    }


def test_platform_decision_for_noncritical_keeps_telegram_as_fallback(monkeypatch):
    monkeypatch.setattr(dg, "TELEGRAM_BOT_TOKEN", "token")
    monkeypatch.setattr(dg, "TELEGRAM_CHAT_ID", "school-chat")

    result = dg.platform_decision_node({
        "email_recipient_count": 3,
        "severity": "Medium",
    })

    assert result == {
        "planned_platforms": ["email"],
        "fallback_platforms": ["telegram"],
    }


def test_drafter_router_retries_only_failed_first_attempt():
    assert dg.drafter_router({"draft_status": "failed", "drafter_attempts": 1}) == "retry_drafter"
    assert dg.drafter_router({"draft_status": "failed", "drafter_attempts": 2}) == "monitor"
    assert dg.drafter_router({"draft_status": "success", "drafter_attempts": 1}) == "monitor"

def test_hitl_checkpoint_marks_high_severity_for_review():
    result = dg.hitl_checkpoint_node({
        "severity": "High",
        "draft_status": "success",
        "monitor": {"actions": []},
    })

    assert result["hitl_required"] is True
    assert result["hitl_reasons"] == [
        "High severity requires human review."
    ]


def test_hitl_checkpoint_marks_monitor_review_action():
    result = dg.hitl_checkpoint_node({
        "severity": "Medium",
        "draft_status": "success",
        "monitor": {
            "actions": [
                {"action": "review_draft", "target": "hitl", "data": {}}
            ]
        },
    })

    assert result["hitl_required"] is True
    assert result["hitl_reasons"] == [
        "Monitor agent recommended draft review."
    ]