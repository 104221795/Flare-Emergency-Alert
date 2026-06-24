from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from backend.config import ROLES
from backend.database import get_db
from backend.models.conversation import Conversation
from backend.models.message import Message
from backend.models.admin import Admin
from backend.services.auth_service import get_current_user
from backend.services.history_visibility import (
    VISIBLE_DELIVERY_MESSAGE_TYPES,
    VISIBLE_DELIVERY_STATUSES,
    get_visible_delivery_message,
)

router = APIRouter(prefix="/api", tags=["conversations"])

@router.get("/conversations")
def get_conversations(
    db: Session = Depends(get_db),
    current_user: Admin = Depends(get_current_user),
):
    can_operate = current_user.role in {
        ROLES["SUPER_ADMIN"],
        ROLES["OPERATOR"],
    }

    query = db.query(Conversation)

    if not can_operate:
        query = (
            query
            .join(Message, Message.conversation_id == Conversation.id)
            .filter(
                Conversation.is_deleted.is_(False),
                Conversation.status == "sent",
                Message.is_deleted.is_(False),
                Message.message_type.in_(VISIBLE_DELIVERY_MESSAGE_TYPES),
                Message.status.in_(VISIBLE_DELIVERY_STATUSES),
            )
            .distinct()
        )

    rows = (
        query
        .order_by(
            Conversation.is_pinned.desc(),
            Conversation.is_highlighted.desc(),
            Conversation.last_message_at.desc().nullslast(),
            Conversation.updated_at.desc(),
            Conversation.created_at.desc(),
        )
        .all()
    )

    results = []

    for row in rows:
        delivery_message = get_visible_delivery_message(db, row.id)

        item = {
            "conversation_id": str(row.id),
            "correlation_id": (
                delivery_message.correlation_id
                if delivery_message
                else None
            ),
            "title": getattr(row, "title", None),
            "status": row.status,
            "created_at": row.created_at,
            "updated_at": getattr(row, "updated_at", None),
            "last_message_at": getattr(row, "last_message_at", None),
        }

        if can_operate:
            item.update(
                {
                    "is_pinned": getattr(row, "is_pinned", False),
                    "is_highlighted": getattr(row, "is_highlighted", False),
                    "is_deleted": getattr(row, "is_deleted", False),
                    "planned_for": getattr(row, "planned_for", None),
                    "deleted_at": getattr(row, "deleted_at", None),
                }
            )
        else:
            item.update(
                {
                    "is_pinned": False,
                    "is_highlighted": False,
                    "is_deleted": False,
                    "planned_for": None,
                    "deleted_at": None,
                }
            )

        results.append(item)

    return results