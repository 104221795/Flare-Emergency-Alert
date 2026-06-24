import re
from typing import Any

from sqlalchemy import func, or_
from sqlalchemy.orm import Session

from backend.models.recipient import Recipient


def normalize_text(value: str | None) -> str | None:
    """Trim text input and convert empty strings to None."""
    if value is None:
        return None

    value = str(value).strip()
    return value or None


def normalize_email(value: str | None) -> str | None:
    """Normalize recipient email values for comparison and storage."""
    value = normalize_text(value)
    if not value:
        return None

    return value.lower()


def normalize_phone(value: str | None) -> str | None:
    """Normalize phone numbers while preserving a leading country-code plus sign."""
    value = normalize_text(value)
    if not value:
        return None

    value = re.sub(r"[^\d+]", "", value)

    if value.startswith("+"):
        return "+" + re.sub(r"\D", "", value[1:])

    return re.sub(r"\D", "", value)


def sanitize_csv_cell(value: Any) -> Any:
    """
    Trim CSV cell text and prevent spreadsheet formula injection.

    Spreadsheet apps may execute cells starting with =, +, -, or @ as formulas.
    Prefixing those values with a single quote keeps imported/exported CSV data safe.
    """
    if not isinstance(value, str):
        return value

    value = value.strip()

    if value.startswith(("=", "+", "-", "@")):
        return "'" + value

    return value


def find_duplicate_recipient(
    db: Session,
    email: str | None = None,
    phone_number: str | None = None,
    exclude_id: int | None = None,
):
    """Find an existing recipient with the same email or phone number."""
    filters = []

    if email:
        filters.append(func.lower(Recipient.email) == email.lower())

    if phone_number:
        filters.append(Recipient.phone_number == phone_number)

    if not filters:
        return None

    query = db.query(Recipient).filter(or_(*filters))

    if exclude_id is not None:
        query = query.filter(Recipient.id != exclude_id)

    return query.first()


def choose_best_recipient(a: Recipient, b: Recipient) -> Recipient:
    """
    Choose which duplicate recipient row should be kept.

    Active recipients are preferred. If both rows have the same active status,
    the older row is kept to preserve existing references and audit history.
    """
    if a.is_active != b.is_active:
        return a if a.is_active else b

    if a.created_at and b.created_at:
        return a if a.created_at <= b.created_at else b

    return a


def dedupe_recipient_rows(rows: list[Recipient]) -> list[Recipient]:
    """Return recipient rows with duplicate email/phone entries collapsed."""
    seen_by_email = {}
    seen_by_phone = {}
    keepers = []
    keeper_indexes = {}

    for row in rows:
        email = normalize_email(row.email)
        phone = normalize_phone(row.phone_number)

        existing = None

        if email and email in seen_by_email:
            existing = seen_by_email[email]

        if phone and phone in seen_by_phone:
            if existing is None:
                existing = seen_by_phone[phone]
            elif seen_by_phone[phone] is not existing:
                existing = choose_best_recipient(existing, seen_by_phone[phone])

        if existing is None:
            if email:
                seen_by_email[email] = row
            if phone:
                seen_by_phone[phone] = row

            keeper_indexes[id(row)] = len(keepers)
            keepers.append(row)
            continue

        winner = choose_best_recipient(existing, row)

        if winner is row:
            if existing.email:
                seen_by_email[normalize_email(existing.email)] = row
            if existing.phone_number:
                seen_by_phone[normalize_phone(existing.phone_number)] = row
            if email:
                seen_by_email[email] = row
            if phone:
                seen_by_phone[phone] = row

            existing_index = keeper_indexes.pop(id(existing), None)

            if existing_index is None:
                keeper_indexes[id(row)] = len(keepers)
                keepers.append(row)
            else:
                keepers[existing_index] = row
                keeper_indexes[id(row)] = existing_index
        else:
            if email and email not in seen_by_email:
                seen_by_email[email] = existing
            if phone and phone not in seen_by_phone:
                seen_by_phone[phone] = existing

    return keepers


def cleanup_duplicate_recipients(db: Session) -> int:
    """Delete duplicate recipient rows and return the number removed."""
    rows = (
        db.query(Recipient)
        .order_by(
            Recipient.is_active.desc(),
            Recipient.created_at.asc(),
        )
        .all()
    )

    seen_by_email = {}
    seen_by_phone = {}
    duplicate_ids = set()

    for row in rows:
        email = normalize_email(row.email)
        phone = normalize_phone(row.phone_number)

        existing = None

        if email and email in seen_by_email:
            existing = seen_by_email[email]

        if phone and phone in seen_by_phone:
            if existing is None:
                existing = seen_by_phone[phone]
            elif seen_by_phone[phone] is not existing:
                existing = choose_best_recipient(existing, seen_by_phone[phone])

        if existing is None:
            if email:
                seen_by_email[email] = row
            if phone:
                seen_by_phone[phone] = row
            continue

        winner = choose_best_recipient(existing, row)
        loser = row if winner is existing else existing

        duplicate_ids.add(loser.id)

        if winner is row:
            if existing.email:
                seen_by_email[normalize_email(existing.email)] = row
            if existing.phone_number:
                seen_by_phone[normalize_phone(existing.phone_number)] = row
            if email:
                seen_by_email[email] = row
            if phone:
                seen_by_phone[phone] = row

    if duplicate_ids:
        duplicate_rows = (
            db.query(Recipient)
            .filter(Recipient.id.in_(duplicate_ids))
            .all()
        )

        for duplicate_row in duplicate_rows:
            db.delete(duplicate_row)

        db.commit()

    return len(duplicate_ids)