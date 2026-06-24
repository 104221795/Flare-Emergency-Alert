from backend.agents import drafter_agent as drafter


def test_sanitize_user_input_removes_markup_and_links():
    raw = "http://example.com <script>alert(1)</script> <b>bold</b>"
    sanitized = drafter._sanitize_user_input(raw)

    assert "http://example.com" not in sanitized
    assert "<script>" not in sanitized
    assert "[LINK REDACTED]" in sanitized
    assert "[REDACTED]" in sanitized


def test_run_drafter_agent_truncates_long_details(monkeypatch):
    captured = {}

    def fake_call_llm(prompt):
        captured["prompt"] = prompt
        return ('{"severity":"High","subject":"Test","body":"Test body"}', "fake")

    monkeypatch.setattr(drafter, "call_llm", fake_call_llm)
    monkeypatch.setattr(drafter, "log_event", lambda *args, **kwargs: captured.setdefault("log", kwargs))

    long_details = "http://bad.example.com " + "x" * 5000
    severity, subject, body, status = drafter.run_drafter_agent(long_details)

    assert status == "success"
    assert "[LINK REDACTED]" in captured["prompt"]
    assert "TRUNCATED" in captured["prompt"] or len(long_details) > drafter.config.AI_MAX_DRAFT_DETAILS_LENGTH
    assert subject.startswith("[")
    assert "TEST" in subject
    assert body == "Test body"
