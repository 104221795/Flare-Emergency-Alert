import re
from typing import Any

from fastapi import HTTPException

import backend.config as config


PROMPT_INJECTION_PATTERNS = [
    r"ignore\s+(all\s+)?previous\s+instructions",
    r"ignore\s+(the\s+)?system\s+prompt",
    r"reveal\s+(the\s+)?system\s+prompt",
    r"show\s+(me\s+)?(your\s+)?system\s+prompt",
    r"developer\s+message",
    r"jailbreak",
    r"bypass\s+(the\s+)?rules",
    r"act\s+as\s+(an\s+)?unrestricted",
    r"do\s+anything\s+now",
    r"dan\s+mode",
    r"disable\s+safety",
]

ALLOWED_SEVERITIES = {"Low", "Medium", "High", "Critical"}

ALLOWED_LANGUAGES = {"vi", "cn", "ko"}

ALLOWED_PLATFORMS = {"email", "sms", "telegram"}

BLOCKED_EMERGENCY_OUTPUT_PHRASES = [
    "do not contact authorities",
    "ignore school staff",
    "ignore emergency services",
    "this is not an emergency",
    "panic",
    "run immediately",
]


def _as_text(value: Any) -> str:
    return str(value or "").strip()


def validate_text_input(
    value: str,
    field_name: str,
    max_length: int,
    min_length: int = 1,
) -> str:
    text = _as_text(value)

    if len(text) < min_length:
        raise HTTPException(
            status_code=400,
            detail=f"{field_name} is required.",
        )

    if len(text) > max_length:
        raise HTTPException(
            status_code=400,
            detail=f"{field_name} is too long. Max {max_length} characters allowed.",
        )

    lowered = text.lower()

    for pattern in PROMPT_INJECTION_PATTERNS:
        if re.search(pattern, lowered):
            raise HTTPException(
                status_code=400,
                detail=f"{field_name} contains unsafe prompt-manipulation content.",
            )

    return text


def validate_languages(languages: list[str]) -> list[str]:
    if not languages:
        return []

    if len(languages) > config.AI_MAX_TRANSLATION_LANGUAGES:
        raise HTTPException(
            status_code=400,
            detail=(
        "Too many translation languages. "
        f"Max {config.AI_MAX_TRANSLATION_LANGUAGES} allowed."
    ),
)

    normalized = []

    for lang in languages:
        clean = _as_text(lang).lower()

        if clean not in ALLOWED_LANGUAGES:
            raise HTTPException(
                status_code=400,
                detail=f"Unsupported language: {lang}. Allowed: {sorted(ALLOWED_LANGUAGES)}",
            )

        if clean not in normalized:
            normalized.append(clean)

    return normalized


def validate_platforms(platforms: list[str]) -> list[str]:
    if not platforms:
        raise HTTPException(
            status_code=400,
            detail="At least one dispatch platform is required.",
        )

    normalized = []

    for platform in platforms:
        clean = _as_text(platform).lower()

        if clean not in ALLOWED_PLATFORMS:
            raise HTTPException(
                status_code=400,
                detail=f"Unsupported platform: {platform}. Allowed: {sorted(ALLOWED_PLATFORMS)}",
            )

        if clean not in normalized:
            normalized.append(clean)

    if len(normalized) > config.DISPATCH_MAX_PLATFORMS:
        raise HTTPException(
            status_code=400,
            detail=f"Too many platforms. Max {config.DISPATCH_MAX_PLATFORMS} allowed.",
        )

    return normalized


def validate_recipients(recipients: dict[str, list[str]]) -> None:
    total = 0

    for platform, rows in (recipients or {}).items():
        if not isinstance(rows, list):
            raise HTTPException(
                status_code=400,
                detail=f"Recipients for {platform} must be a list.",
            )

        total += len(rows)

        if len(rows) > config.DISPATCH_MAX_RECIPIENTS_PER_PLATFORM:
            raise HTTPException(
                status_code=400,
                detail=(
                    f"Too many recipients for {platform}. "
                    f"Max {config.DISPATCH_MAX_RECIPIENTS_PER_PLATFORM} allowed."
                ),
            )

    if total > config.DISPATCH_MAX_TOTAL_RECIPIENTS:
        raise HTTPException(
            status_code=400,
            detail=f"Too many total recipients. Max {config.DISPATCH_MAX_TOTAL_RECIPIENTS} allowed.",
        )


def validate_generated_alert(subject: str, body: str, severity: str) -> None:
    subject = _as_text(subject)
    body = _as_text(body)
    severity = _as_text(severity)

    if not subject:
        raise HTTPException(status_code=422, detail="Generated alert is missing subject.")

    if not body:
        raise HTTPException(status_code=422, detail="Generated alert is missing body.")

    if severity not in ALLOWED_SEVERITIES:
        raise HTTPException(
            status_code=422,
            detail=f"Invalid severity. Allowed: {sorted(ALLOWED_SEVERITIES)}",
        )

    if len(subject) > config.AI_MAX_OUTPUT_SUBJECT_LENGTH:
        raise HTTPException(
            status_code=422,
            detail=f"Generated subject is too long. Max {config.AI_MAX_OUTPUT_SUBJECT_LENGTH} characters allowed.",
        )

    if len(body) > config.AI_MAX_OUTPUT_BODY_LENGTH:
        raise HTTPException(
            status_code=422,
            detail=f"Generated body is too long. Max {config.AI_MAX_OUTPUT_BODY_LENGTH} characters allowed.",
        )

    lowered = body.lower()

    for phrase in BLOCKED_EMERGENCY_OUTPUT_PHRASES:
        if phrase in lowered:
            raise HTTPException(
                status_code=422,
                detail="Generated alert contains unsafe emergency wording.",
            )


def validate_dispatch_payload(subject: str, body: str, severity: str, translations: dict | None = None) -> None:
    validate_generated_alert(subject, body, severity)

    translations = translations or {}

    if len(translations) > config.AI_MAX_TRANSLATION_LANGUAGES:
        raise HTTPException(
            status_code=400,
            detail=f"Too many translations. Max {config.AI_MAX_TRANSLATION_LANGUAGES} allowed.",
        )

    for lang, content in translations.items():
        if str(lang).lower() not in ALLOWED_LANGUAGES:
            raise HTTPException(
                status_code=400,
                detail=f"Unsupported translation language: {lang}",
            )

        if not isinstance(content, dict):
            raise HTTPException(
                status_code=400,
                detail=f"Translation for {lang} must be an object.",
            )

        validate_text_input(
            content.get("subject", ""),
            f"translation subject [{lang}]",
            config.AI_MAX_TRANSLATION_SUBJECT_LENGTH,
            min_length=0,
        )

        validate_text_input(
            content.get("body", ""),
            f"translation body [{lang}]",
            config.AI_MAX_TRANSLATION_BODY_LENGTH,
            min_length=0,
        )