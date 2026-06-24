from backend.graphs import translation_graph as tg


def test_translation_graph_runs_translator_then_monitor(monkeypatch):
    calls = []

    def fake_translator(original_content, target_langs, correlation_id):
        calls.append(
            (
                "translator",
                original_content,
                target_langs,
                correlation_id,
            )
        )

        return {
            "translations": {
                "vi": {
                    "subject": "VI",
                    "body": "Body VI",
                }
            },
            "status": "success",
            "confidence_score": 0.95,
            "similarity_scores": {"vi": 0.95},
            "numeric_mismatches": {"vi": False},
            "failed_languages": [],
            "flagged": False,
        }

    monkeypatch.setattr(tg, "run_translator_agent", fake_translator)
    monkeypatch.setattr(
        tg,
        "run_monitoring_workflow",
        lambda correlation_id: {
            "actions": [],
            "metrics": {
                "ok": True,
            },
        },
    )

    result = tg.translate_alert_workflow(
        subject="Alert",
        body="Body",
        languages=["vi"],
        correlation_id="corr-1",
    )

    assert calls == [
        (
            "translator",
            {
                "subject": "Alert",
                "body": "Body",
            },
            ["vi"],
            "corr-1",
        )
    ]

    assert result["status"] == "success"
    assert result["translations"]["vi"]["subject"] == "VI"
    assert result["confidence_score"] == 0.95
    assert result["monitor"] == {
        "actions": [],
        "metrics": {
            "ok": True,
        },
    }