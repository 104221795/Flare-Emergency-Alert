from sqlalchemy.orm import Session
from backend.models.audit_log import AuditLog


def save_audit_log(
    db: Session,
    correlation_id: str,
    event_type: str,
    status: str,
    actor: str | None = None,
    admin_id: int | None = None,
    metadata: dict | None = None,
):
    log = AuditLog(
        correlation_id=correlation_id,
        event_type=event_type,
        status=status,
        admin_id=admin_id,
        actor=actor,
        meta_data=metadata or {},
    )

    db.add(log)