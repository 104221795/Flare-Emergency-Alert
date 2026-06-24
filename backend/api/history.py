from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from datetime import datetime, timezone

from backend.database import get_db
from backend.config import ROLES
from backend.models.conversation import Conversation
from backend.models.message import Message
from backend.models.admin import Admin
from backend.services.auth_service import get_current_user, require_operator_or_admin_dep
from backend.services.history_visibility import (
    VISIBLE_DELIVERY_MESSAGE_TYPES,
    VISIBLE_DELIVERY_STATUSES,
    get_visible_delivery_message,
    is_visible_delivery_message,
)

router = APIRouter()


@router.get("/api/conversation/{conversation_id}")
def get_conversation(
    conversation_id: str,
    db: Session = Depends(get_db),
    current_user: Admin = Depends(get_current_user),
):
    can_operate = current_user.role in {
        ROLES["SUPER_ADMIN"],
        ROLES["OPERATOR"],
    }

    conversation = (
        db.query(Conversation)
        .filter(Conversation.id == conversation_id)
        .first()
    )

    if not conversation:
        raise HTTPException(status_code=404, detail="Conversation not found")

    if not can_operate and (
        conversation.is_deleted
        or conversation.status != "sent"
    ):
        raise HTTPException(status_code=404, detail="Conversation not found")

    messages_query = db.query(Message).filter(
        Message.conversation_id == conversation_id
    )

    if not can_operate:
        messages_query = messages_query.filter(
            Message.is_deleted.is_(False),
            Message.message_type.in_(VISIBLE_DELIVERY_MESSAGE_TYPES),
            Message.status.in_(VISIBLE_DELIVERY_STATUSES),
        )

    messages = (
        messages_query
        .order_by(Message.created_at.asc(), Message.id.asc())
        .all()
    )

    if not can_operate and not messages:
        raise HTTPException(status_code=404, detail="Conversation not found")

    result = []

    for m in messages:
        message_payload = {
            "id": m.id,
            "role": m.role,
            "type": m.message_type,
            "status": getattr(m, "status", None),
            "severity": m.severity,
            "subject": m.subject,
            "body": m.body,
            "language": m.language,
            "correlation_id": m.correlation_id,
            "external_id": getattr(m, "external_id", None),
            "translations": m.translations,
            "similarity_scores": m.similarity_scores,
            "created_at": m.created_at,
            "updated_at": getattr(m, "updated_at", None),
        }

        if can_operate:
            message_payload.update(
                {
                    "confidence": m.confidence_score,
                    "flagged": m.flagged,
                    "is_pinned": getattr(m, "is_pinned", False),
                    "is_highlighted": getattr(m, "is_highlighted", False),
                    "is_deleted": getattr(m, "is_deleted", False),
                    "edited_at": getattr(m, "edited_at", None),
                    "deleted_at": getattr(m, "deleted_at", None),
                    "planned_for": getattr(m, "planned_for", None),
                    "agent_name": getattr(m, "agent_name", None),
                    "agent_type": getattr(m, "agent_type", None),
                }
            )
        else:
            message_payload.update(
                {
                    "confidence": None,
                    "flagged": False,
                    "is_pinned": False,
                    "is_highlighted": False,
                    "is_deleted": False,
                    "edited_at": None,
                    "deleted_at": None,
                    "planned_for": None,
                    "agent_name": None,
                    "agent_type": None,
                }
            )

        result.append(message_payload)

    delivery_message = get_visible_delivery_message(db, conversation.id)

    payload = {
        "conversation_id": str(conversation.id),
        "correlation_id": (
            delivery_message.correlation_id
            if delivery_message
            else None
        ),
        "title": getattr(conversation, "title", None),
        "status": conversation.status,
        "created_at": conversation.created_at,
        "updated_at": getattr(conversation, "updated_at", None),
        "last_message_at": getattr(conversation, "last_message_at", None),
        "messages": result,
    }

    if can_operate:
        payload.update(
            {
                "is_pinned": getattr(conversation, "is_pinned", False),
                "is_highlighted": getattr(conversation, "is_highlighted", False),
                "is_deleted": getattr(conversation, "is_deleted", False),
                "planned_for": getattr(conversation, "planned_for", None),
                "deleted_at": getattr(conversation, "deleted_at", None),
                "notes": getattr(conversation, "notes", None),
            }
        )
    else:
        payload.update(
            {
                "is_pinned": False,
                "is_highlighted": False,
                "is_deleted": False,
                "planned_for": None,
                "deleted_at": None,
                "notes": None,
            }
        )

    return payload

@router.get("/api/history/resumable")
def get_resumable_workflows(
    db: Session = Depends(get_db),
    current_user: Admin = Depends(require_operator_or_admin_dep),
):
    """Return unfinished alert workflows that an operator can resume."""
    workflows = (
        db.query(Conversation)
        .filter(Conversation.is_deleted.is_(False))
        .order_by(Conversation.updated_at.desc())
        .all()
    )

    results = []

    for workflow in workflows:
        messages = (
            db.query(Message)
            .filter(Message.conversation_id == workflow.id)
            .order_by(Message.created_at.asc())
            .all()
        )

        has_draft = any(
            message.message_type == "draft"
            for message in messages
        )

        has_translation = any(
            message.message_type == "translation"
            for message in messages
        )

        was_sent = any(
            is_visible_delivery_message(message)
            for message in messages
        )

        if (has_draft or has_translation) and not was_sent:
            stage = "translation_ready" if has_translation else "draft_ready"

            results.append(
                {
                    "conversation_id": str(workflow.id),
                    "title": workflow.title or "Untitled Workflow",
                    "updated_at": workflow.updated_at,
                    "stage": stage,
                }
            )

    return results[:5]