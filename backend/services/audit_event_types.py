ADMIN_AUDIT_EVENT_TYPES = {
    "create_recipient",
    "update_recipient",
    "toggle_recipient",
    "import_recipient",
    "admin_role_update",
}


def is_admin_audit_event(event_type: str | None) -> bool:
    """Return whether an audit event belongs in the admin dashboard audit log."""
    return event_type in ADMIN_AUDIT_EVENT_TYPES