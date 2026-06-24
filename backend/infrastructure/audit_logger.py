from backend.logger import get_logger
from backend.database import SessionLocal
from backend.models.audit_log import AuditLog

logger = get_logger(__name__)


def log_event(
    event_type,
    status,
    metadata=None,
    correlation_id=None,
    actor=None,
    admin_id=None,
):
    db = SessionLocal()
    try:
        safe_metadata = dict(metadata or {})

        row = AuditLog(
            event_type=event_type,
            status=status,
            meta_data=safe_metadata,
            correlation_id=correlation_id,
            actor=actor,
            admin_id=admin_id,
        )
        db.add(row)
        db.commit()

        logger.info(
            "AUDIT | event=%s status=%s correlation_id=%s metadata=%s",
            event_type,
            status,
            correlation_id,
            metadata,
        )
    except Exception:
        db.rollback()
        logger.exception(
            "AUDIT WRITE FAILED | event=%s status=%s correlation_id=%s",
            event_type,
            status,
            correlation_id,
        )
    finally:
        db.close()


def get_logs(correlation_id=None):
    db = SessionLocal()

    try:
        query = db.query(AuditLog).order_by(AuditLog.created_at.asc())

        if correlation_id:
            query = query.filter(AuditLog.correlation_id == correlation_id)

        rows = query.all()

        return [
            {
                "event_type": row.event_type,
                "status": row.status,
                "metadata": row.meta_data,
                "correlation_id": row.correlation_id,
                "actor": row.actor,
                "admin_id": row.admin_id,
                "created_at": row.created_at.isoformat() if row.created_at else None,
            }
            for row in rows
        ]

    except Exception:
        logger.exception("AUDIT READ FAILED | correlation_id=%s", correlation_id)
        return []

    finally:
        db.close()

def get_filtered_logs(event_types=None, limit=100):
    db = None

    try:
        db = SessionLocal()

        query = db.query(
            AuditLog.event_type,
            AuditLog.status,
            AuditLog.meta_data,
            AuditLog.correlation_id,
            AuditLog.actor,
            AuditLog.admin_id,
            AuditLog.created_at,
        )

        if event_types:
            query = query.filter(
                AuditLog.event_type.in_(list(event_types))
            )

        rows = (
            query
            .order_by(AuditLog.created_at.desc())
            .limit(limit)
            .all()
        )

        return [
            {
                "event_type": row.event_type,
                "status": row.status,
                "metadata": row.meta_data,
                "correlation_id": row.correlation_id,
                "actor": row.actor,
                "admin_id": row.admin_id,
                "created_at": (
                    row.created_at.isoformat()
                    if row.created_at
                    else None
                ),
            }
            for row in rows
        ]

    except Exception:
        logger.exception(
            "AUDIT FILTERED READ FAILED | event_types=%s limit=%s",
            event_types,
            limit,
        )
        return []

    finally:
        if db is not None:
            db.close()