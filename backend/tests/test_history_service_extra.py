from types import SimpleNamespace

from backend.services.history_service import HistoryService


class FakeDb:
    def __init__(self):
        self.added = []
        self.flushed = 0
        self.refreshed = []

    def add(self, obj):
        if not getattr(obj, "id", None):
            obj.id = f"id-{len(self.added) + 1}"
        self.added.append(obj)

    def flush(self):
        self.flushed += 1

    def refresh(self, obj):
        self.refreshed.append(obj)


def test_history_service_save_user_message_creates_input_message_and_updates_conversation(monkeypatch):
    fake_convo = SimpleNamespace(
        id="conv-1",
        title=None,
        last_message_at=None,
        updated_at=None,
    )
    fake_db = FakeDb()

    monkeypatch.setattr(
        HistoryService,
        "get_conversation",
        lambda db, conversation_id, include_deleted=False: fake_convo,
    )

    message = HistoryService.save_user_message(
        fake_db,
        "conv-1",
        "Emergency details",
        severity="High",
    )

    assert message in fake_db.added
    assert message.role == "user"
    assert message.message_type == "input"
    assert message.body == "Emergency details"
    assert message.severity == "High"
    assert message.status == "saved"
    assert fake_convo.title == "Emergency details"
    assert fake_convo.last_message_at is not None
    assert fake_convo.updated_at is not None


def test_history_service_save_translation_persists_one_message_per_language(monkeypatch):
    fake_convo = SimpleNamespace(id="conv-1", last_message_at=None, updated_at=None)
    fake_db = FakeDb()

    monkeypatch.setattr(
        HistoryService,
        "get_conversation",
        lambda db, conversation_id, include_deleted=False: fake_convo,
    )

    messages = HistoryService.save_translation(
        fake_db,
        "conv-1",
        {
            "vi": {"subject": "VI", "body": "Body"},
            "ko": {"subject": "KO", "body": "Body KO"},
        },
        {"vi": 0.95, "ko": 0.9},
        0.95,
        False,
        "corr-2",
        agent_name="translator_agent",
        agent_type="translator",
    )

    assert isinstance(messages, list)
    assert len(messages) == 2

    vi_message = next(msg for msg in messages if msg.language == "vi")
    ko_message = next(msg for msg in messages if msg.language == "ko")

    assert vi_message.message_type == "translation"
    assert vi_message.role == "assistant"
    assert vi_message.subject == "VI"
    assert vi_message.body == "Body"
    assert vi_message.translations == {"vi": {"subject": "VI", "body": "Body"}}
    assert vi_message.similarity_scores == {"vi": 0.95}
    assert vi_message.confidence_score == 0.95
    assert vi_message.flagged is False
    assert vi_message.agent_name == "translator_agent"
    assert vi_message.agent_type == "translator"
    assert vi_message.status == "translated"

    assert ko_message.message_type == "translation"
    assert ko_message.similarity_scores == {"ko": 0.9}
    assert fake_convo.last_message_at is not None