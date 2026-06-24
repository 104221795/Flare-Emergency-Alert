from sqlalchemy import Column, Integer, String
from sqlalchemy.orm import relationship

from backend.database import Base


class Admin(Base):
    __tablename__ = "admin"

    id = Column(Integer, primary_key=True)
    username = Column(String(50), unique=True, nullable=False)
    password = Column(String(255), nullable=False)
    email = Column(String(100), unique=True, nullable=False)
    google_sub = Column(String(255), unique=True, nullable=True)
    role = Column(String(20), default="viewer", nullable=False)

    audit_logs = relationship("AuditLog", back_populates="admin")

    password_reset_tokens = relationship(
        "PasswordResetToken",
        back_populates="admin",
        cascade="all, delete-orphan",
    )