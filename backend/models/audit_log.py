from sqlalchemy import Column, DateTime, ForeignKey, Integer, JSON, String
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func

from backend.database import Base


class AuditLog(Base):
    __tablename__ = "audit_logs"

    id = Column(Integer, primary_key=True)

    correlation_id = Column(String(100), nullable=False, index=True)
    event_type = Column(String(50), nullable=False, index=True)
    status = Column(String(20), nullable=False, index=True)

    admin_id = Column(
        Integer,
        ForeignKey("admin.id", ondelete="SET NULL", name="fk_audit_logs_admin_id"),
        nullable=True,
        index=True,
    )
    actor = Column(String(100), nullable=True)

    meta_data = Column(JSON, nullable=True)

    created_at = Column(DateTime(timezone=True), nullable=False, server_default=func.now())

    admin = relationship("Admin", back_populates="audit_logs")