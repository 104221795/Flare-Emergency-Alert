import uuid

from sqlalchemy import Boolean, Column, DateTime, String, Text
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func

from backend.database import Base, GUID


class Conversation(Base):
    """
    Stores one alert workflow.

    The table/model name is kept for backward compatibility with existing
    API payloads. User-facing copy should call this a workflow instead of
    a conversation.
    """
    __tablename__ = "conversations"

    id = Column(GUID(), primary_key=True, default=uuid.uuid4)

    title = Column(String(255), nullable=True)
    status = Column(String(20), nullable=False, default="active")

    is_pinned = Column(Boolean, nullable=False, default=False)
    is_highlighted = Column(Boolean, nullable=False, default=False)
    is_deleted = Column(Boolean, nullable=False, default=False)

    planned_for = Column(DateTime(timezone=True), nullable=True)
    deleted_at = Column(DateTime(timezone=True), nullable=True)
    last_message_at = Column(DateTime(timezone=True), nullable=True)

    created_at = Column(DateTime(timezone=True), nullable=False, server_default=func.now())
    updated_at = Column(
        DateTime(timezone=True),
        nullable=False,
        server_default=func.now(),
        onupdate=func.now(),
    )

    notes = Column(Text, nullable=True)

    messages = relationship(
        "Message",
        back_populates="conversation",
        cascade="all, delete-orphan",
        order_by=(
            "desc(Message.is_pinned), desc(Message.is_highlighted), "
            "Message.created_at, Message.id"
        ),
    )