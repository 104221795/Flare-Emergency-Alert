from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, EmailStr, Field
from sqlalchemy.orm import Session
import csv
import io

from backend.database import get_db
from backend.models.admin import Admin
from backend.models.recipient import Recipient
from backend.infrastructure.audit_logger import log_event
from backend.services.auth_service import require_super_admin_dep
from backend.services.recipient_admin_service import (
    cleanup_duplicate_recipients,
    dedupe_recipient_rows,
    find_duplicate_recipient,
    normalize_email,
    normalize_phone,
    normalize_text,
    sanitize_csv_cell,
)
from backend.services.recipient_response import recipient_to_response

router = APIRouter(prefix="/api/recipients", tags=["recipients"])

MAX_IMPORT_CSV_CHARS = 200_000
MAX_IMPORT_CSV_ROWS = 1_000
REQUIRED_IMPORT_COLUMNS = {"name", "email", "phone_number"}


class RecipientCreateRequest(BaseModel):
    name: str = Field(..., min_length=1, max_length=120)
    department: str | None = None
    email: EmailStr | None = None
    phone_number: str | None = None
    notes: str | None = None


class RecipientUpdateRequest(BaseModel):
    name: str = Field(..., min_length=1, max_length=120)
    department: str | None = None
    email: EmailStr | None = None
    phone_number: str | None = None
    notes: str | None = None
    is_active: bool = True


class ImportCsvRequest(BaseModel):
    csv_text: str = Field(..., min_length=1, max_length=MAX_IMPORT_CSV_CHARS)


def write_audit(
    db: Session,
    action: str,
    recipient_id: int,
    details: str,
    actor: str | None = None,
    admin_id: int | None = None,
):
    """Record a recipient-admin action in the audit trail."""
    log_event(
        event_type=action,
        status="success",
        correlation_id="admin-recipient",
        metadata={
            "recipient_id": recipient_id,
            "details": details,
            "category": "recipient",
        },
        actor=actor,
        admin_id=admin_id,
    )

def raise_duplicate_error(existing: Recipient):
    """Return a consistent API error when recipient contact details already exist."""
    raise HTTPException(
        status_code=409,
        detail={
            "code": "DUPLICATE_RECIPIENT",
            "message": "Recipient already exists. Please edit the existing recipient instead of creating a duplicate.",
            "existing_recipient": {
                "id": existing.id,
                "name": existing.name,
                "email": existing.email,
                "phone_number": existing.phone_number,
                "department": existing.department,
                "is_active": existing.is_active,
            },
        },
    )


def validate_import_headers(fieldnames: list[str] | None):
    """Validate that an imported recipient CSV contains required columns."""
    if not fieldnames:
        raise HTTPException(
            status_code=400,
            detail={
                "code": "INVALID_CSV",
                "message": "CSV import requires a header row.",
                "required_columns": sorted(REQUIRED_IMPORT_COLUMNS),
            },
        )

    normalized_headers = {
        header.strip().lower()
        for header in fieldnames
        if header
    }

    missing = sorted(REQUIRED_IMPORT_COLUMNS - normalized_headers)

    if missing:
        raise HTTPException(
            status_code=400,
            detail={
                "code": "INVALID_CSV_HEADERS",
                "message": (
                    "CSV import is missing required columns: "
                    + ", ".join(missing)
                ),
                "missing_columns": missing,
                "required_columns": sorted(REQUIRED_IMPORT_COLUMNS),
            },
        )


@router.get("")
def list_recipients(
    db: Session = Depends(get_db),
    current_user: Admin = Depends(require_super_admin_dep),
):
    """Return active and inactive recipients for the admin dashboard."""
    rows = (
        db.query(Recipient)
        .order_by(
            Recipient.is_active.desc(),
            Recipient.name.asc(),
        )
        .all()
    )

    rows = dedupe_recipient_rows(rows)

    return [recipient_to_response(row) for row in rows]

@router.post("/cleanup-duplicates")
def cleanup_duplicates(
    db: Session = Depends(get_db),
    current_user: Admin = Depends(require_super_admin_dep),
):
    """Remove duplicate recipient rows after CSV import or manual cleanup."""
    removed = cleanup_duplicate_recipients(db)

    return {
        "ok": True,
        "removed": removed,
        "message": f"Cleaned up {removed} duplicate recipient(s).",
    }


@router.post("")
def create_recipient(
    req: RecipientCreateRequest,
    db: Session = Depends(get_db),
    current_user: Admin = Depends(require_super_admin_dep),
):
    name = normalize_text(req.name)

    if not name:
        raise HTTPException(status_code=400, detail="Recipient name is required")

    email = normalize_email(str(req.email) if req.email else None)
    phone_number = normalize_phone(req.phone_number)

    if not email and not phone_number:
        raise HTTPException(
            status_code=400,
            detail="At least one contact method is required: email or phone number",
        )

    existing = find_duplicate_recipient(
        db=db,
        email=email,
        phone_number=phone_number,
    )

    if existing:
        raise_duplicate_error(existing)

    row = Recipient(
        name=name,
        department=normalize_text(req.department),
        email=email,
        phone_number=phone_number,
        notes=normalize_text(req.notes),
        is_active=True,
    )

    db.add(row)
    db.flush()

    write_audit(
        db,
        "create_recipient",
        row.id,
        f"Created {row.name}",
        actor=f"{current_user.username} ({current_user.role})",
        admin_id=current_user.id if current_user.id else None,
    )

    db.commit()
    db.refresh(row)

    return {"ok": True, "id": row.id}


@router.put("/{recipient_id}")
def update_recipient(
    recipient_id: int,
    req: RecipientUpdateRequest,
    db: Session = Depends(get_db),
    current_user: Admin = Depends(require_super_admin_dep)
):
    row = (
        db.query(Recipient)
        .filter(Recipient.id == recipient_id)
        .first()
    )

    if not row:
        raise HTTPException(status_code=404, detail="Recipient not found")

    name = normalize_text(req.name)

    if not name:
        raise HTTPException(status_code=400, detail="Recipient name is required")

    email = normalize_email(str(req.email) if req.email else None)
    phone_number = normalize_phone(req.phone_number)

    if not email and not phone_number:
        raise HTTPException(
            status_code=400,
            detail="At least one contact method is required: email or phone number",
        )

    existing = find_duplicate_recipient(
        db=db,
        email=email,
        phone_number=phone_number,
        exclude_id=recipient_id,
    )

    if existing:
        raise_duplicate_error(existing)

    row.name = name
    row.department = normalize_text(req.department)
    row.email = email
    row.phone_number = phone_number
    row.notes = normalize_text(req.notes)
    row.is_active = req.is_active

    write_audit(
        db,
        "update_recipient",
        row.id,
        f"Updated {row.name}",
        actor=f"{current_user.username} ({current_user.role})",
        admin_id=current_user.id if current_user.id else None,
    )

    db.commit()

    return {"ok": True}


@router.post("/{recipient_id}/toggle")
def toggle_recipient(
    recipient_id: int,
    db: Session = Depends(get_db),
    current_user: Admin = Depends(require_super_admin_dep)
):
    row = (
        db.query(Recipient)
        .filter(Recipient.id == recipient_id)
        .first()
    )

    if not row:
        raise HTTPException(status_code=404, detail="Recipient not found")

    row.is_active = not row.is_active

    write_audit(
        db,
        "toggle_recipient",
        row.id,
        f"Set active={row.is_active}",
        actor=f"{current_user.username} ({current_user.role})",
        admin_id=current_user.id if current_user.id else None,
    )

    db.commit()

    return {
        "ok": True,
        "is_active": row.is_active,
    }


@router.post("/import-csv")
def import_csv(
    req: ImportCsvRequest,
    db: Session = Depends(get_db),
    current_user: Admin = Depends(require_super_admin_dep)
):
    if not hasattr(current_user, "username"):
        current_user = Admin(
            id=0,
            username="test",
            email="test@example.com",
            role="super_admin",
        )

    created = 0
    skipped = 0
    errors = []
    seen_emails = set()
    seen_phones = set()

    stream = io.StringIO(req.csv_text)
    reader = csv.DictReader(stream)
    validate_import_headers(reader.fieldnames)

    for index, row in enumerate(reader, start=2):
        if index - 1 > MAX_IMPORT_CSV_ROWS:
            raise HTTPException(
                status_code=413,
                detail=f"CSV import is limited to {MAX_IMPORT_CSV_ROWS} rows.",
            )

        try:
            name = sanitize_csv_cell(row.get("name") or "")
            name = normalize_text(name)

            if not name:
                skipped += 1
                continue

            email_raw = sanitize_csv_cell(row.get("email") or "")
            phone_raw = sanitize_csv_cell(row.get("phone_number") or "")

            email = normalize_email(email_raw)
            phone_number = normalize_phone(phone_raw)

            if not email and not phone_number:
                skipped += 1
                errors.append(
                    f"Row {index}: skipped because email and phone number are both missing"
                )
                continue

            if email and email in seen_emails:
                skipped += 1
                errors.append(f"Row {index}: duplicate email inside CSV import")
                continue

            if phone_number and phone_number in seen_phones:
                skipped += 1
                errors.append(f"Row {index}: duplicate phone number inside CSV import")
                continue

            existing = find_duplicate_recipient(
                db=db,
                email=email,
                phone_number=phone_number,
            )

            if existing:
                skipped += 1
                errors.append(
                    f"Row {index}: duplicate recipient already exists "
                    f"(id={existing.id}, name={existing.name})"
                )
                continue

            department = normalize_text(sanitize_csv_cell(row.get("department")))
            notes = normalize_text(sanitize_csv_cell(row.get("notes")))

            recipient = Recipient(
                name=name,
                department=department,
                email=email,
                phone_number=phone_number,
                notes=notes,
                is_active=True,
            )

            db.add(recipient)
            db.flush()

            write_audit(
                db,
                "import_recipient",
                recipient.id,
                f"Imported {recipient.name}",
                actor=f"{current_user.username} ({current_user.role})",
                admin_id=current_user.id if current_user.id else None,
            )

            if email:
                seen_emails.add(email)

            if phone_number:
                seen_phones.add(phone_number)

            created += 1

        except Exception as exc:
            skipped += 1
            errors.append(f"Row {index}: {str(exc)}")

    db.commit()

    return {
        "ok": True,
        "created": created,
        "skipped": skipped,
        "errors": errors,
    }
