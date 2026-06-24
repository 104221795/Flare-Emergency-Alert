import re

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from backend.database import get_db
from backend.models.admin import Admin
from backend.services.audit_event_types import (
    ADMIN_AUDIT_EVENT_TYPES,
    is_admin_audit_event,
)
from backend.services.auth_service import require_operator_or_admin_dep
from backend.infrastructure.audit_logger import get_filtered_logs, get_logs
from backend.services.monitor_summary_service import build_monitor_summary

# Define router with prefix to avoid repeating /api in every route decorator
router = APIRouter(prefix="/api", tags=["monitor"])


def _redact_pii_value(value):
    if isinstance(value, dict):
        return {
            key: _redact_pii_value(row)
            for key, row in value.items()
        }

    if isinstance(value, list):
        return [_redact_pii_value(row) for row in value]

    if not isinstance(value, str):
        return value

    redacted = re.sub(
        r"[\w.\-+%]+@[\w.\-]+\.[A-Za-z]{2,}",
        "[REDACTED_EMAIL]",
        value,
    )
    redacted = re.sub(
        r"(?<!\w)(\+?\d[\d\s().-]{7,}\d)(?!\w)",
        "[REDACTED_PHONE]",
        redacted,
    )

    return redacted

ROLE_LABELS = {
    "super_admin": "Super Admin",
    "operator": "Operator",
    "viewer": "Viewer",
}


def _format_role_label(role: str | None) -> str:
    """Convert stored role values into user-facing role labels."""
    if not role:
        return "Unknown Role"

    return ROLE_LABELS.get(role, str(role).replace("_", " ").title())


def _format_actor(actor: str | None, admin_id: int | None, admins_by_id: dict[int, Admin]) -> str | None:
    """Return actor text with role label when the admin row is available."""
    if admin_id is not None:
        try:
            admin = admins_by_id.get(int(admin_id))
        except (TypeError, ValueError):
            admin = None

        if admin:
            return f"{admin.username} ({_format_role_label(admin.role)})"

    if not actor:
        return None

    return (
        str(actor)
        .replace("(super_admin)", "(Super Admin)")
        .replace("(operator)", "(Operator)")
        .replace("(viewer)", "(Viewer)")
    )

def _load_admins_by_id(db) -> dict[int, Admin]:
    """
    Return admin rows keyed by ID when a real DB session is available.

    Some unit tests call get_monitor_summary() directly, so the FastAPI
    dependency can still be a Depends object instead of a SQLAlchemy session.
    """
    if not hasattr(db, "query"):
        return {}

    return {
        admin.id: admin
        for admin in db.query(Admin).all()
    }


@router.get("/monitor/summary")
def get_monitor_summary(
    db: Session = Depends(get_db),
    current_user: Admin = Depends(require_operator_or_admin_dep),
):
    """
    Fetch system-wide health and activity summary.

    Recent system events exclude admin-dashboard audit events so monitor activity
    stays focused on workflow, AI, dispatch, and delivery operations.
    """
    logs = get_logs()

    summary = build_monitor_summary(logs)

    admins_by_id = _load_admins_by_id(db)

    safe_logs = []

    for log in reversed(logs):
        if len(safe_logs) >= 30:
            break

        metadata = (
            log.get("meta_data")
            or log.get("metadata")
            or {}
        )

        event_type = (
            log.get("event_type")
            or log.get("event")
            or log.get("action")
        )

        if is_admin_audit_event(event_type):
            continue

        safe_logs.append({
            "timestamp": (
                log.get("created_at")
                or log.get("timestamp")
            ),
            "level": log.get("level") or "INFO",
            "event": event_type,
            "status": log.get("status"),
            "details": _redact_pii_value(metadata.get("details")),
            "actor": _redact_pii_value(
                _format_actor(
                    log.get("actor") or metadata.get("actor"),
                    log.get("admin_id"),
                    admins_by_id,
                )
            ),
            "admin_id": log.get("admin_id"),
        })

    safe_logs.reverse()

    return {
        **summary,
        "recent_logs": safe_logs,
    }

@router.get("/audit/logs")
def get_audit_logs(
    current_user: Admin = Depends(require_operator_or_admin_dep),
):
    rows = get_filtered_logs(
        event_types=ADMIN_AUDIT_EVENT_TYPES,
        limit=100,
    )

    safe_rows = []

    for row in rows:
        metadata = (
            row.get("meta_data")
            or row.get("metadata")
            or {}
        )

        created_at = row.get("created_at")
        timestamp = row.get("timestamp") or created_at

        safe_rows.append({
            "event_type": row.get("event_type"),
            "status": row.get("status"),
            "metadata": _redact_pii_value(metadata),
            "meta_data": _redact_pii_value(metadata),
            "correlation_id": row.get("correlation_id"),
            "actor": _redact_pii_value(
                row.get("actor") or metadata.get("actor")
            ),
            "admin_id": row.get("admin_id"),
            "created_at": created_at,
            "timestamp": timestamp,
        })

    return safe_rows