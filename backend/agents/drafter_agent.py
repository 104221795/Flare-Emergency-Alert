import json
import os
import re
from typing import Optional, Tuple

import backend.config as config
from backend.logger import get_logger
from backend.infrastructure.llm_gateway import call_llm
from backend.infrastructure.audit_logger import log_event


logger = get_logger(__name__)

SEVERITY_LABEL_MAP = {
    "Low": "UPDATE",
    "Medium": "IMPORTANT NOTICE",
    "High": "URGENT",
    "Critical": "IMMEDIATE ACTION REQUIRED",
}

def _format_subject(severity: str, raw_subject: str) -> str:
    label = SEVERITY_LABEL_MAP.get(severity, "IMPORTANT NOTICE")

    subject = (raw_subject or "School Notification").strip()

    # Remove existing prefix if model added something weird
    if subject.startswith("[") and "]" in subject:
        subject = subject.split("]", 1)[1].strip()

    # Clean formatting
    subject = subject.rstrip(".! ")
    subject = subject.upper()

    return f"[{label}] {subject}"


def _load_drafter_prompt_template() -> Optional[str]:
    base_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
    templates_dir = os.path.join(base_dir, "prompts")
    file_path = os.path.join(templates_dir, "drafter_prompt.txt")

    if not os.path.isfile(file_path):
        logger.warning("drafter_prompt.txt not found at %s", file_path)
        return None

    try:
        with open(file_path, "r", encoding="utf-8") as fh:
            return fh.read()
    except Exception as e:
        logger.error("Failed to read drafter_prompt.txt: %s", e)
        return None


def _extract_tag(content: str, tag: str) -> Optional[str]:
    if not content:
        return None
    m = re.search(fr"<{tag}>(.*?)</{tag}>", content, re.S | re.I)
    return m.group(1).strip() if m else None


def _sanitize_user_input(text: str) -> str:
    if not text:
        return ""

    # Remove prompt-injection markers and inline code fences.
    text = text.replace("```", "")
    text = re.sub(r"<[^>]+>", "[REDACTED]", text)
    text = re.sub(r"https?://\S+", "[LINK REDACTED]", text)

    return text.strip()


def _truncate_text(text: str, max_length: int) -> str:
    if len(text) <= max_length:
        return text
    return text[:max_length].rstrip() + "\n[TRUNCATED]"


def _escape_newlines_in_json_strings(s: str) -> str:
    result = []
    in_string = False
    escaped = False

    for ch in s:
        if ch == '"' and not escaped:
            in_string = not in_string
            result.append(ch)
        elif ch == "\n" and in_string:
            result.append("\\n")
        else:
            result.append(ch)

        if ch == "\\" and not escaped:
            escaped = True
        else:
            escaped = False

    return "".join(result)

def _load_json_object(text: str) -> Optional[dict]:
    text = text.replace("```json", "").replace("```", "").replace("\r", "").strip()

    candidates = [text]

    json_match = re.search(r"\{.*\}", text, re.S)
    if json_match:
        candidates.append(json_match.group(0))

    for candidate in candidates:
        try:
            obj = json.loads(candidate)
            if isinstance(obj, dict):
                return obj
        except Exception:
            pass

        try:
            fixed = _escape_newlines_in_json_strings(candidate)
            obj = json.loads(fixed)
            if isinstance(obj, dict):
                return obj
        except Exception:
            pass

    return None

def _salvage_response(text: str, details: str):
    """
    Recover usable content from messy LLM output when strict JSON fails.
    """

    raw = text or ""

    # Severity detection
    severity = "Medium"

    for level in ["Critical", "High", "Medium", "Low"]:
        if re.search(rf"\b{level}\b", raw, re.I):
            severity = level
            break

    # Subject extraction
    subject = None

    subject_match = re.search(
        r'"subject"\s*:\s*"([^"]+)"',
        raw,
        re.I
    )

    if subject_match:
        subject = subject_match.group(1).strip()

    if not subject:
        subject = "School Notification"

    # Body extraction
    body = None

    body_match = re.search(
        r'"body"\s*:\s*"(.+?)"',
        raw,
        re.I | re.S
    )

    if body_match:
        body = body_match.group(1).strip()

    # If body missing, use everything after "Dear"
    if not body:
        prose_match = re.search(
            r"(Dear\s.+)",
            raw,
            re.I | re.S
        )

        if prose_match:
            body = prose_match.group(1).strip()

    if not body:
        body = _fallback_message(details)

    return severity, _format_subject(severity, subject), body

def _parse_response(text: str, details: str) -> Tuple[str, str, str, bool]:
    default_severity = "Medium"
    default_subject = "Important: School Notification"

    logger.debug("RAW MODEL OUTPUT:\n%s", text)

    if not text or not text.strip():
        subject = _format_subject(default_severity, default_subject)
        return default_severity, subject, _fallback_message(details), True

    obj = _load_json_object(text)
    if obj is None:
        logger.warning("Failed strict JSON parse. Attempting salvage parse.")

        try:
            severity, subject, body = _salvage_response(text, details)

            logger.info("Recovered draft from malformed model output")

            return severity, subject, body, False

        except Exception:
            logger.warning("Salvage parse failed. Using fallback message.")

            subject = _format_subject(default_severity, default_subject)
            return default_severity, subject, _fallback_message(details), True

    severity = str(obj.get("severity") or default_severity).strip()
    raw_subject = str(obj.get("subject") or obj.get("title") or default_subject).strip()
    body = str(obj.get("body") or obj.get("message") or obj.get("content") or "").strip()

    if severity not in {"Low", "Medium", "High", "Critical"}:
        severity = default_severity

    if not body:
        subject = _format_subject(default_severity, default_subject)
        return default_severity, subject, _fallback_message(details), True

    subject = _format_subject(severity, raw_subject)
    return severity, subject, body, False


def _fallback_message(details: str) -> str:
    return (
        f"Dear Parents and Guardians,\n\n"
        f"We are currently reviewing an incident reported at the school.\n\n"
        f"Details received: {details}\n\n"
        f"We will provide further updates as soon as more information is confirmed. "
        f"Please follow instructions from the school administration.\n\n"
        f"Sincerely,\n"
        f"Emergency Alert System"
    )

def run_drafter_agent(
    details: str,
    incident_type: str = "General Urgent Notice",
    correlation_id: str = None,
    actor: Optional[str] = None,
    admin_id: Optional[int] = None,
) -> Tuple[str, str, str, str]:
    details = _sanitize_user_input(details or "")
    details = _truncate_text(details, config.AI_MAX_DRAFT_DETAILS_LENGTH)

    log_event(
        event_type="draft_started",
        status="pending",
        metadata={
            "incident_type": incident_type,
            "details_length": len(details),
        },
        correlation_id=correlation_id,
        actor=actor,
        admin_id=admin_id,
    )

    # Load system prompt template if available
    template_text = _load_drafter_prompt_template()
    if template_text:
        role = _extract_tag(template_text, "role") or ""
        context = _extract_tag(template_text, "context") or ""
        task_txt = _extract_tag(template_text, "task") or ""
        tools_instruction = _extract_tag(template_text, "tools_instruction") or ""
        rules = _extract_tag(template_text, "rules") or ""
        output_format = _extract_tag(template_text, "output_format") or ""
        constraint = _extract_tag(template_text, "constraint") or ""

        drafter_prompt = "\n\n".join([p for p in (role, context, task_txt, tools_instruction, rules, output_format, constraint) if p])
    else:
        drafter_prompt = (
            "You are an emergency-message drafter. Produce a concise, clear emergency message "
            "for parents and staff. Include what happened, who is affected, required actions, "
            "and any timing. Keep it suitable for email and under ~200 words. Use a neutral, calm tone."
        )

    prompt = f"""{drafter_prompt}

Incident Type:
{incident_type}

User-provided incident details:
{details}
"""

    try:
        text, provider = call_llm(prompt)
        logger.info("Draft generation used provider=%s text_len=%d", provider, len(text))
        
        severity, subject, body, used_fallback = _parse_response(text, details)

        subject = subject.strip()
        body = body.strip()

        if len(subject) > 140:
            subject = subject[:140].rstrip()

        if len(body) > 2500:
            body = body[:2500].rstrip() + "\n\nSincerely,\nEmergency Alert System"

        draft_status = "fallback" if used_fallback else "success"

        log_event(
            event_type="draft_generated",
            status=draft_status,
            metadata={
                "severity": severity,
                "subject": subject,
                "used_fallback": used_fallback,
                "provider": provider,
            },
            correlation_id=correlation_id,
            actor=actor,
            admin_id=admin_id,
        )

        return severity, subject, body, draft_status
    except Exception as e:
        logger.warning("No LLM backend produced text; returning fallback message | %s", e)
        default_severity = "Medium"
        default_subj = _format_subject(default_severity, "School Notification")
        body = _fallback_message(details)

        log_event(
            event_type="draft_generated",
            status="failed",
            metadata={"reason": "fallback_used"},
            correlation_id=correlation_id,
            actor=actor,
            admin_id=admin_id,
        )

        return default_severity, default_subj, body, "failed"