from types import SimpleNamespace

from backend.services.recipient_admin_service import (
    choose_best_recipient,
    dedupe_recipient_rows,
    normalize_email,
    normalize_phone,
    normalize_text,
    sanitize_csv_cell,
)


def test_normalize_text_trims_empty_values():
    assert normalize_text("  Parent A  ") == "Parent A"
    assert normalize_text("   ") is None
    assert normalize_text(None) is None


def test_normalize_email_lowercases_and_trims():
    assert normalize_email("  USER@Example.COM ") == "user@example.com"


def test_normalize_phone_keeps_digits_and_leading_plus():
    assert normalize_phone(" +84 912-345-678 ") == "+84912345678"
    assert normalize_phone("(091) 234-5678") == "0912345678"


def test_sanitize_csv_cell_blocks_formula_injection():
    assert sanitize_csv_cell("=IMPORTXML('x')") == "'=IMPORTXML('x')"
    assert sanitize_csv_cell(" normal text ") == "normal text"


def test_choose_best_recipient_prefers_active_row():
    active = SimpleNamespace(is_active=True, created_at=None)
    inactive = SimpleNamespace(is_active=False, created_at=None)

    assert choose_best_recipient(active, inactive) is active


def test_dedupe_recipient_rows_collapses_duplicate_email():
    first = SimpleNamespace(
        id=1,
        email="parent@example.com",
        phone_number=None,
        is_active=True,
        created_at=None,
    )
    duplicate = SimpleNamespace(
        id=2,
        email="PARENT@example.com",
        phone_number=None,
        is_active=True,
        created_at=None,
    )

    assert dedupe_recipient_rows([first, duplicate]) == [first]