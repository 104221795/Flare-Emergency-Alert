from datetime import datetime, timezone
from typing import List, Optional

from sqlalchemy.orm import Session

from backend.models.conversation import Conversation
from backend.models.message import Message


def utc_now() -> datetime:
    """Return the current timezone-aware UTC timestamp."""
    return datetime.now(timezone.utc)


class HistoryService:
    """Persist and retrieve alert workflow history records."""
    @staticmethod
    def create_conversation(
        db: Session,
        title: Optional[str] = None,
        planned_for: Optional[datetime] = None,
        is_pinned: bool = False,
        is_highlighted: bool = False,
        notes: Optional[str] = None,
    ):
        """Create a new alert workflow history record."""
        now = utc_now()

        convo = Conversation(
            title=title,
            status="active",
            is_pinned=is_pinned,
            is_highlighted=is_highlighted,
            is_deleted=False,
            planned_for=planned_for,
            notes=notes,
            created_at=now,
            updated_at=now,
            last_message_at=None,
        )

        db.add(convo)
        db.flush()
        db.refresh(convo)

        return convo.id

    @staticmethod
    def get_conversation(db: Session, conversation_id: str, include_deleted: bool = False):
        query = db.query(Conversation).filter(Conversation.id == conversation_id)

        if not include_deleted:
            query = query.filter(Conversation.is_deleted.is_(False))

        return query.first()

    @staticmethod
    def list_conversations(
        db: Session,
        include_deleted: bool = False,
        only_pinned: bool = False,
        only_highlighted: bool = False,
        only_planned: bool = False,
    ) -> List[Conversation]:
        query = db.query(Conversation)

        if not include_deleted:
            query = query.filter(Conversation.is_deleted.is_(False))

        if only_pinned:
            query = query.filter(Conversation.is_pinned.is_(True))

        if only_highlighted:
            query = query.filter(Conversation.is_highlighted.is_(True))

        if only_planned:
            query = query.filter(Conversation.planned_for.isnot(None))

        return (
            query.order_by(
                Conversation.is_pinned.desc(),
                Conversation.is_highlighted.desc(),
                Conversation.last_message_at.desc().nullslast(),
                Conversation.updated_at.desc(),
                Conversation.created_at.desc(),
            )
            .all()
        )

    @staticmethod
    def update_conversation_title(db: Session, conversation_id: str, title: str):
        convo = HistoryService.get_conversation(db, conversation_id, include_deleted=True)
        if not convo:
            return None

        convo.title = title
        convo.updated_at = utc_now()
        db.flush()
        return convo

    @staticmethod
    def pin_conversation(db: Session, conversation_id: str, pinned: bool = True):
        convo = HistoryService.get_conversation(db, conversation_id, include_deleted=True)
        if not convo:
            return None

        convo.is_pinned = pinned
        convo.updated_at = utc_now()
        db.flush()
        return convo

    @staticmethod
    def highlight_conversation(db: Session, conversation_id: str, highlighted: bool = True):
        convo = HistoryService.get_conversation(db, conversation_id, include_deleted=True)
        if not convo:
            return None

        convo.is_highlighted = highlighted
        convo.updated_at = utc_now()
        db.flush()
        return convo

    @staticmethod
    def plan_conversation(db: Session, conversation_id: str, planned_for: Optional[datetime]):
        convo = HistoryService.get_conversation(db, conversation_id, include_deleted=True)
        if not convo:
            return None

        convo.planned_for = planned_for
        convo.updated_at = utc_now()
        db.flush()
        return convo

    @staticmethod
    def soft_delete_conversation(db: Session, conversation_id: str) -> bool:
        convo = HistoryService.get_conversation(db, conversation_id, include_deleted=True)
        if not convo:
            return False

        now = utc_now()
        convo.is_deleted = True
        convo.deleted_at = now
        convo.status = "deleted"
        convo.updated_at = now

        (
            db.query(Message)
            .filter(
                Message.conversation_id == conversation_id,
                Message.is_deleted.is_(False),
            )
            .update(
                {
                    Message.is_deleted: True,
                    Message.deleted_at: now,
                    Message.updated_at: now,
                    Message.status: "deleted",
                },
                synchronize_session=False,
            )
        )

        db.flush()
        return True

    @staticmethod
    def restore_conversation(db: Session, conversation_id: str) -> bool:
        convo = HistoryService.get_conversation(db, conversation_id, include_deleted=True)
        if not convo:
            return False

        now = utc_now()
        convo.is_deleted = False
        convo.deleted_at = None
        convo.status = "active"
        convo.updated_at = now

        (
            db.query(Message)
            .filter(Message.conversation_id == conversation_id)
            .update(
                {
                    Message.is_deleted: False,
                    Message.deleted_at: None,
                    Message.updated_at: now,
                },
                synchronize_session=False,
            )
        )

        db.flush()
        return True

    @staticmethod
    def _touch_conversation(db: Session, conversation_id: str):
        convo = HistoryService.get_conversation(db, conversation_id, include_deleted=True)
        if not convo:
            return

        now = utc_now()
        convo.updated_at = now
        convo.last_message_at = now
        db.flush()

    @staticmethod
    def _create_message(
        db: Session,
        *,
        conversation_id: str,
        role: str,
        message_type: str,
        body: Optional[str] = None,
        subject: Optional[str] = None,
        severity: Optional[str] = None,
        correlation_id: Optional[str] = None,
        language: Optional[str] = None,
        similarity_scores: Optional[dict] = None,
        confidence_score: Optional[float] = None,
        flagged: Optional[bool] = None,
        planned_for: Optional[datetime] = None,
        is_pinned: bool = False,
        is_highlighted: bool = False,
        agent_name: Optional[str] = None,
        agent_type: Optional[str] = None,
        status: Optional[str] = None,
        translations: Optional[dict] = None,
    ) -> Message:
        """Create a persisted workflow message and update parent workflow timestamps."""
        now = utc_now()

        msg = Message(
            conversation_id=conversation_id,
            correlation_id=correlation_id,
            role=role,
            message_type=message_type,
            language=language,
            severity=severity,
            subject=subject,
            body=body,
            translations=translations,
            similarity_scores=similarity_scores,
            confidence_score=confidence_score,
            flagged=flagged if flagged is not None else False,
            is_pinned=is_pinned,
            is_highlighted=is_highlighted,
            is_deleted=False,
            planned_for=planned_for,
            agent_name=agent_name,
            agent_type=agent_type,
            status=status,
            created_at=now,
            updated_at=now,
        )

        db.add(msg)
        db.flush()
        HistoryService._touch_conversation(db, conversation_id)
        return msg
    
    @staticmethod
    def _generate_conversation_title(message: str, conversation_id: str) -> str:
        text = (message or "").strip()
        if text:
            text = " ".join(text.split())
            return text[:80]

        short_id = str(conversation_id)[:8]
        return f"Incident {short_id}"

    @staticmethod
    def save_user_message(
        db: Session,
        conversation_id: str,
        message: str,
        severity: Optional[str] = None,
        planned_for: Optional[datetime] = None,
    ):
        msg = HistoryService._create_message(
            db=db,
            conversation_id=conversation_id,
            role="user",
            message_type="input",
            body=message,
            severity=severity,
            planned_for=planned_for,
            status="saved",
        )

        convo = HistoryService.get_conversation(db, conversation_id, include_deleted=True)
        if convo and not getattr(convo, "title", None):
            convo.title = HistoryService._generate_conversation_title(message, conversation_id)
            convo.updated_at = utc_now()
            db.flush()

        return msg

    @staticmethod
    def save_draft(
        db: Session,
        conversation_id: str,
        subject: str,
        body: str,
        severity: Optional[str],
        correlation_id: str,
        agent_name: Optional[str] = None,
        agent_type: Optional[str] = None,
    ):
        return HistoryService._create_message(
            db=db,
            conversation_id=conversation_id,
            correlation_id=correlation_id,
            role="assistant",
            message_type="draft",
            subject=subject,
            body=body,
            severity=severity,
            agent_name=agent_name,
            agent_type=agent_type,
            status="draft",
        )

    @staticmethod
    def save_translation(
        db: Session,
        conversation_id: str,
        translations: dict,
        similarity_scores: dict,
        confidence_score: float,
        flagged: bool,
        correlation_id: str,
        agent_name: Optional[str] = None,
        agent_type: Optional[str] = None,
    ):
        """Persist one translation message per translated language."""
        saved_messages = []

        for lang, translated in translations.items():
            if not translated:
                continue

            msg = HistoryService._create_message(
                db=db,
                conversation_id=conversation_id,
                correlation_id=correlation_id,
                role="assistant",
                message_type="translation",
                language=lang,
                subject=translated.get("subject"),
                body=translated.get("body"),
                translations={lang: translated},
                similarity_scores={lang: similarity_scores.get(lang)},
                confidence_score=confidence_score,
                flagged=flagged,
                agent_name=agent_name,
                agent_type=agent_type,
                status="translated",
            )
            saved_messages.append(msg)

        return saved_messages

    @staticmethod
    def save_email_sent(
        db: Session,
        conversation_id: str,
        subject: str,
        body: str,
        severity: Optional[str],
        correlation_id: str,
        status: str = "sent",
    ):
        return HistoryService._create_message(
            db=db,
            conversation_id=conversation_id,
            correlation_id=correlation_id,
            role="system",
            message_type="email_sent",
            subject=subject,
            body=body,
            severity=severity,
            status=status,
        )

    @staticmethod
    def save_telegram_sent(
        db: Session,
        conversation_id: str,
        subject: str,
        body: str,
        severity: Optional[str],
        correlation_id: str,
        status: str = "sent",
    ):
        return HistoryService._create_message(
            db=db,
            conversation_id=conversation_id,
            correlation_id=correlation_id,
            role="system",
            message_type="telegram_sent",
            subject=subject,
            body=body,
            severity=severity,
            status=status,
        )

    @staticmethod
    def save_sms_sent(
        db: Session,
        conversation_id: str,
        subject: str,
        body: str,
        severity: Optional[str],
        correlation_id: str,
        sms_results: Optional[list] = None,
    ):
        """
        Save SMS delivery records.

        When provider results are available, one Message row is stored per
        recipient so MacroDroid callbacks can update delivery status precisely.
        """
        if sms_results:
            saved = []
            for r in sms_results:
                msg = HistoryService._create_message(
                    db=db,
                    conversation_id=conversation_id,
                    correlation_id=correlation_id,
                    role="system",
                    message_type="sms_sent",
                    subject=subject,
                    body=r.get("recipient", body),   # store recipient phone in body for traceability
                    severity=severity,
                    status=r.get("status", "pending"),
                )
                # Store the provider callback ID so SMS status updates target this row.
                if msg and r.get("message_id"):
                    msg.external_id = r["message_id"]
                    db.flush()
                saved.append(msg)
            return saved
        else:
            # Legacy fallback – no per-recipient tracking
            return HistoryService._create_message(
                db=db,
                conversation_id=conversation_id,
                correlation_id=correlation_id,
                role="system",
                message_type="sms_sent",
                subject=subject,
                body=body,
                severity=severity,
                status="pending",
            )


    @staticmethod
    def get_conversation_history(
        db: Session,
        conversation_id: str,
        include_deleted: bool = False,
    ) -> List[Message]:
        query = db.query(Message).filter(Message.conversation_id == conversation_id)

        if not include_deleted:
            query = query.filter(Message.is_deleted.is_(False))

        return (
            query.order_by(
                Message.is_pinned.desc(),
                Message.is_highlighted.desc(),
                Message.created_at.asc(),
            )
            .all()
        )
    
    @staticmethod
    def pin_message(db: Session, message_id: int, pinned: bool = True):
        msg = db.query(Message).filter(Message.id == message_id).first()
        if not msg:
            return None

        msg.is_pinned = pinned
        msg.updated_at = utc_now()
        db.flush()
        return msg

    @staticmethod
    def highlight_message(db: Session, message_id: int, highlighted: bool = True):
        msg = db.query(Message).filter(Message.id == message_id).first()
        if not msg:
            return None

        msg.is_highlighted = highlighted
        msg.updated_at = utc_now()
        db.flush()
        return msg
    
    @staticmethod
    def plan_message(db: Session, message_id: int, planned_for: Optional[datetime]):
        msg = db.query(Message).filter(Message.id == message_id).first()
        if not msg:
            return None

        msg.planned_for = planned_for
        msg.updated_at = utc_now()
        db.flush()
        return msg
    
    @staticmethod
    def edit_message(
        db: Session,
        message_id: int,
        subject: Optional[str] = None,
        body: Optional[str] = None,
        severity: Optional[str] = None,
    ):
        msg = db.query(Message).filter(Message.id == message_id).first()
        if not msg:
            return None

        if subject is not None:
            msg.subject = subject
        if body is not None:
            msg.body = body
        if severity is not None:
            msg.severity = severity

        now = utc_now()
        msg.edited_at = now
        msg.updated_at = now
        db.flush()
        return msg

    @staticmethod
    def soft_delete_message(db: Session, message_id: int) -> bool:
        msg = db.query(Message).filter(Message.id == message_id).first()
        if not msg:
            return False

        now = utc_now()
        msg.is_deleted = True
        msg.deleted_at = now
        msg.updated_at = now
        msg.status = "deleted"
        db.flush()
        return True
    

    @staticmethod
    def update_sms_status(db, message_id: str, status: str) -> bool:
        """Update one SMS delivery row from the MacroDroid callback message ID."""
        normalized_status = str(status or "").lower().strip()

        if normalized_status not in {"delivered", "failed"}:
            return False

        msg = db.query(Message).filter(
            Message.external_id == message_id,
        ).first()

        if not msg:
            return False

        current_status = str(msg.status or "").lower().strip()

        if normalized_status == "delivered":
            msg.status = "delivered"

        elif normalized_status == "failed":
            if current_status == "delivered":
                msg.status = "delivered"
            else:
                msg.status = "failed"

        msg.updated_at = utc_now()
        db.flush()
        return True