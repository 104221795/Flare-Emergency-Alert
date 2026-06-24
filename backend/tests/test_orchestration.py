from backend.api import orchestration as orch


class FakeDB:
    def __init__(self, conversation_status="approved"):
        self.committed = False
        self.rolled_back = False
        self.conversation = type(
            "FakeConversation",
            (),
            {
                "id": "conversation-1",
                "status": conversation_status,
            },
        )()

    def query(self, model):
        return self

    def filter(self, *args, **kwargs):
        return self

    def first(self):
        return self.conversation

    def add(self, row):
        self.added = getattr(self, "added", [])
        self.added.append(row)

    def flush(self):
        pass

    def commit(self):
        self.committed = True

    def rollback(self):
        self.rolled_back = True

def fake_admin():
    return orch.Admin(
        id=1,
        username="admin",
        email="admin@example.com",
        role="super_admin",
    )


def test_orchestrate_send_invokes_dispatch_graph_with_selected_platforms_and_fallback_recipients(monkeypatch):
    captured_state = {}
    saved = []

    class FakeGraph:
        def invoke(self, state, config=None):
            captured_state.update(state)
            return {
                "last_delivery": {
                    "ok": True,
                    "results": {
                        "email": {"ok": True, "results": [{"recipient": "a@example.com", "status": "sent"}]},
                        "telegram": {"ok": True, "results": [{"recipient": "school-chat", "status": "sent"}]},
                    },
                },
                "delivery_attempts": [
                    {
                        "results": {
                            "email": {"ok": True, "results": [{"recipient": "a@example.com", "status": "sent"}]},
                            "telegram": {"ok": True, "results": [{"recipient": "school-chat", "status": "sent"}]},
                        }
                    }
                ],
                "monitor": {"metrics": {"retry_count": 0}},
            }

    monkeypatch.setattr(orch, "build_dispatch_graph", lambda: FakeGraph())
    monkeypatch.setattr(orch, "_resolve_scoped_emails", lambda db, scope: ["a@example.com"])
    monkeypatch.setattr(orch, "_resolve_scoped_phones", lambda db, scope: [])
    monkeypatch.setattr(orch, "TELEGRAM_BOT_TOKEN", "token")
    monkeypatch.setattr(orch, "TELEGRAM_CHAT_ID", "school-chat")
    monkeypatch.setattr(orch, "get_logs", lambda correlation_id=None: [])

    monkeypatch.setattr(
        orch,
        "save_audit_log",
        lambda *args, **kwargs: None,
    )

    monkeypatch.setattr(
        orch.HistoryService,
        "save_email_sent",
        staticmethod(lambda *args, **kwargs: saved.append("email")),
    )
    monkeypatch.setattr(
        orch.HistoryService,
        "save_telegram_sent",
        staticmethod(lambda *args, **kwargs: saved.append("telegram")),
    )

    req = orch.DispatchRequest(
        conversation_id="conversation-1",
        subject="Alert",
        body="Body",
        severity="High",
        translations={},
        correlation_id="corr-1",
        planned_platforms=["email", "telegram"],
        recipient_scope="all",
        confirmation_text="SEND",
    )

    response = orch.orchestrate_send(
        req,
        background_tasks=orch.BackgroundTasks(),
        db=FakeDB(),
        current_user=fake_admin(),
    )

    assert captured_state["platforms"] == ["email", "telegram"]
    assert captured_state["recipients"] == {
        "email": ["a@example.com"],
        "telegram": ["school-chat"],
    }
    assert captured_state["retry_counts"] == {}
    assert captured_state["fallback_history"] == []
    assert captured_state["delivery_attempts"] == []
    assert saved == ["email", "telegram"]
    assert response["ok"] is True
    assert response["planned_platforms"] == ["email", "telegram"]


def test_orchestrate_send_keeps_telegram_as_fallback_when_only_email_selected(monkeypatch):
    captured_state = {}

    class FakeGraph:
        def invoke(self, state, config=None):
            captured_state.update(state)
            return {
                "last_delivery": {"ok": True, "results": {"email": {"ok": True}}},
                "delivery_attempts": [{"results": {"email": {"ok": True}}}],
                "monitor": {"metrics": {}},
            }

    monkeypatch.setattr(orch, "build_dispatch_graph", lambda: FakeGraph())
    monkeypatch.setattr(orch, "_resolve_scoped_emails", lambda db, scope: ["a@example.com"])
    monkeypatch.setattr(orch, "_resolve_scoped_phones", lambda db, scope: [])
    monkeypatch.setattr(orch, "TELEGRAM_BOT_TOKEN", "token")
    monkeypatch.setattr(orch, "TELEGRAM_CHAT_ID", "school-chat")
    monkeypatch.setattr(orch, "get_logs", lambda correlation_id=None: [])

    monkeypatch.setattr(
        orch,
        "save_audit_log",
        lambda *args, **kwargs: None,
    )

    req = orch.DispatchRequest(
        conversation_id="conversation-1",
        subject="Alert",
        body="Body",
        severity="Medium",
        translations={},
        correlation_id="corr-2",
        planned_platforms=["email"],
        recipient_scope="all",
    )

    response = orch.orchestrate_send(
        req,
        background_tasks=orch.BackgroundTasks(),
        db=FakeDB(),
        current_user=fake_admin(),
    )

    assert captured_state["platforms"] == ["email"]
    assert captured_state["recipients"]["telegram"] == ["school-chat"]
    assert response["planned_platforms"] == ["email"]


def test_orchestrate_send_rejects_when_selected_platform_has_no_usable_recipients(monkeypatch):
    monkeypatch.setattr(orch, "_resolve_scoped_emails", lambda db, scope: [])
    monkeypatch.setattr(orch, "_resolve_scoped_phones", lambda db, scope: [])
    monkeypatch.setattr(orch, "TELEGRAM_BOT_TOKEN", None)
    monkeypatch.setattr(orch, "TELEGRAM_CHAT_ID", None)

    req = orch.DispatchRequest(
        conversation_id="conversation-1",
        subject="Alert",
        body="Body",
        severity="Medium",
        translations={},
        correlation_id="corr-3",
        planned_platforms=["email"],
        recipient_scope="all",
    )

    try:
        orch.orchestrate_send(
            req,
            background_tasks=orch.BackgroundTasks(),
            db=FakeDB(),
            current_user=fake_admin(),
        )
    except orch.HTTPException as exc:
        assert exc.status_code == 400
        assert "No usable recipients" in exc.detail
    else:
        raise AssertionError("Expected HTTPException")


def test_orchestrate_send_rejects_without_conversation_id():
    req = orch.DispatchRequest(
        subject="Alert",
        body="Body",
        severity="Medium",
        translations={},
        correlation_id="corr-no-conversation",
        planned_platforms=["email"],
        recipient_scope="all",
    )

    try:
        orch.orchestrate_send(
            req,
            background_tasks=orch.BackgroundTasks(),
            db=FakeDB(),
            current_user=fake_admin(),
        )
    except orch.HTTPException as exc:
        assert exc.status_code == 400
        assert exc.detail == "Alert must be generated and reviewed before dispatch."
    else:
        raise AssertionError("Expected HTTPException")


def test_orchestrate_send_rejects_unapproved_conversation():
    req = orch.DispatchRequest(
        conversation_id="conversation-1",
        subject="Alert",
        body="Body",
        severity="Medium",
        translations={},
        correlation_id="corr-unapproved",
        planned_platforms=["email"],
        recipient_scope="all",
    )

    try:
        orch.orchestrate_send(
            req,
            background_tasks=orch.BackgroundTasks(),
            db=FakeDB(conversation_status="draft_ready"),
            current_user=fake_admin(),
        )
    except orch.HTTPException as exc:
        assert exc.status_code == 400
        assert exc.detail == "Alert must be generated and reviewed before dispatch."
    else:
        raise AssertionError("Expected HTTPException")
