from sqlalchemy import (
    Boolean,
    Column,
    DateTime,
    Float,
    ForeignKey,
    Integer,
    JSON,
    String,
    Text,
)
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func

from backend.database import Base, GUID


class Message(Base):
    """Stores one persisted workflow event, draft, translation, or delivery record."""
    __tablename__ = "messages"

    id = Column(Integer, primary_key=True)

    conversation_id = Column(
        GUID(),
        ForeignKey("conversations.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )

    correlation_id = Column(String(100), nullable=True, index=True)

    # Tracks provider-specific delivery IDs, especially SMS callback message IDs.
    external_id = Column(String(100), nullable=True, index=True)

    role = Column(String(20), nullable=False)
    message_type = Column(String(30), nullable=False, index=True)

    language = Column(String(20), nullable=True)
    severity = Column(String(20), nullable=True)

    subject = Column(Text, nullable=True)
    body = Column(Text, nullable=True)

    translations = Column(JSON, nullable=True)
    similarity_scores = Column(JSON, nullable=True)

    confidence_score = Column(Float, nullable=True)
    flagged = Column(Boolean, nullable=False, default=False)

    is_pinned = Column(Boolean, nullable=False, default=False)
    is_highlighted = Column(Boolean, nullable=False, default=False)
    is_deleted = Column(Boolean, nullable=False, default=False)

    planned_for = Column(DateTime(timezone=True), nullable=True)
    deleted_at = Column(DateTime(timezone=True), nullable=True)
    edited_at = Column(DateTime(timezone=True), nullable=True)

    agent_name = Column(String(100), nullable=True)
    agent_type = Column(String(50), nullable=True)
    status = Column(String(30), nullable=True)

    created_at = Column(DateTime(timezone=True), nullable=False, server_default=func.now())
    updated_at = Column(
        DateTime(timezone=True),
        nullable=False,
        server_default=func.now(),
        onupdate=func.now(),
    )

    conversation = relationship("Conversation", back_populates="messages")