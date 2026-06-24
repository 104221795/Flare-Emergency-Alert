from datetime import datetime, timezone
from types import SimpleNamespace

from backend.services.recipient_response import recipient_to_response


def test_recipient_to_response_preserves_admin_fields():
    created_at = datetime(2026, 5, 17, tzinfo=timezone.utc)
    updated_at = datetime(2026, 5, 18, tzinfo=timezone.utc)

    row = SimpleNamespace(
        id=1,
        name="Parent One",
        department="Grade 5",
        email="parent@example.com",
        phone_number="+84912345678",
        notes="Primary guardian",
        is_active=True,
        created_at=created_at,
        updated_at=updated_at,
    )

    assert recipient_to_response(row) == {
        "id": 1,
        "name": "Parent One",
        "department": "Grade 5",
        "email": "parent@example.com",
        "phone_number": "+84912345678",
        "notes": "Primary guardian",
        "is_active": True,
        "created_at": created_at,
        "updated_at": updated_at,
    }