from backend.models.recipient import Recipient


def recipient_to_response(row: Recipient) -> dict:
    """Serialize a recipient row for admin API responses."""
    return {
        "id": row.id,
        "name": row.name,
        "department": row.department,
        "email": row.email,
        "phone_number": row.phone_number,
        "notes": row.notes,
        "is_active": row.is_active,
        "created_at": row.created_at,
        "updated_at": row.updated_at,
    }