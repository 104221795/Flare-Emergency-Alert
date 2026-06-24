from sqlalchemy.orm import Session

from backend.models.recipient import Recipient


def get_active_recipients(db: Session):
    return (
        db.query(Recipient)
        .filter(Recipient.is_active.is_(True))
        .order_by(Recipient.name.asc())
        .all()
    )


def _department_scope_values(scope: str) -> set[str]:
    if not scope or scope == "all":
        return set()

    values = set()

    for part in str(scope).split(","):
        part = part.strip()

        if not part.startswith("department:"):
            continue

        value = part.split(":", 1)[1].strip().lower()

        if value:
            values.add(value)

    return values


def _filter_recipients_by_scope(recipients, scope: str):
    if not scope or scope == "all":
        return recipients

    department_values = _department_scope_values(scope)

    if not department_values:
        return []

    return [
        recipient
        for recipient in recipients
        if (recipient.department or "").strip().lower() in department_values
    ]


def get_all_recipient_emails(db: Session) -> list[str]:
    recipients = get_active_recipients(db)

    return [
        recipient.email
        for recipient in recipients
        if recipient.email
    ]


def get_all_recipient_phones(db: Session) -> list[str]:
    recipients = get_active_recipients(db)

    return [
        recipient.phone_number
        for recipient in recipients
        if recipient.phone_number
    ]


def get_filtered_recipient_emails(
    db: Session,
    scope: str,
) -> list[str]:
    recipients = _filter_recipients_by_scope(
        get_active_recipients(db),
        scope,
    )

    return [
        recipient.email
        for recipient in recipients
        if recipient.email
    ]


def get_filtered_recipient_phones(
    db: Session,
    scope: str,
) -> list[str]:
    recipients = _filter_recipients_by_scope(
        get_active_recipients(db),
        scope,
    )

    return [
        recipient.phone_number
        for recipient in recipients
        if recipient.phone_number
    ]