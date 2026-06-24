from backend.models.message import Message


VISIBLE_DELIVERY_MESSAGE_TYPES = {
    "email_sent",
    "sms_sent",
    "telegram_sent",
}

VISIBLE_DELIVERY_STATUSES = {
    "sent",
    "delivered",
    "success",
}


def is_visible_delivery_message(message) -> bool:
    """Return whether a message is safe for viewer-role history output."""
    return (
        message.message_type in VISIBLE_DELIVERY_MESSAGE_TYPES
        and message.status in VISIBLE_DELIVERY_STATUSES
    )


def get_visible_delivery_message(db, conversation_id):
    """
    Return the latest visible delivery message for a sent alert workflow
    """
    return (
        db.query(Message)
        .filter(
            Message.conversation_id == conversation_id,
            Message.is_deleted.is_(False),
            Message.message_type.in_(VISIBLE_DELIVERY_MESSAGE_TYPES),
            Message.status.in_(VISIBLE_DELIVERY_STATUSES),
        )
        .order_by(Message.created_at.desc(), Message.id.desc())
        .first()
    )