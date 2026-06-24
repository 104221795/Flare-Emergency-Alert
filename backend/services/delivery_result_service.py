from backend.services.history_service import HistoryService


SUCCESS_STATUSES = {"sent", "delivered", "success"}
PENDING_STATUSES = {"pending", "queued", "sending"}
FAILURE_STATUSES = {"failed", "error"}


def delivery_history_status(platform_result) -> str:
    if not isinstance(platform_result, dict):
        return "failed"

    if platform_result.get("ok") is False:
        return "failed"

    rows = platform_result.get("results", []) or []

    if rows:
        statuses = [
            str(row.get("status", "")).lower()
            for row in rows
            if isinstance(row, dict)
        ]

        if any(status in FAILURE_STATUSES for status in statuses):
            return "failed"

        if any(status in PENDING_STATUSES for status in statuses):
            return "pending"

        if statuses and all(status in SUCCESS_STATUSES for status in statuses):
            return "sent"

    raw_status = str(platform_result.get("status", "")).lower()

    if raw_status in FAILURE_STATUSES:
        return "failed"

    if raw_status in PENDING_STATUSES:
        return "pending"

    if raw_status in SUCCESS_STATUSES:
        return "sent"

    if platform_result.get("ok") is True:
        return "sent"

    return "failed"


def latest_delivery_results(delivery_attempts: list[dict]) -> dict:
    delivery_results = {}

    for attempt in delivery_attempts or []:
        for platform, platform_result in (attempt.get("results", {}) or {}).items():
            delivery_results[platform] = platform_result

    return delivery_results

def pending_sms_message_ids(delivery_results: dict) -> list[str]:
    sms_result = delivery_results.get("sms") or {}

    if not isinstance(sms_result, dict):
        return []

    pending_ids = []

    for row in sms_result.get("results", []) or []:
        if not isinstance(row, dict):
            continue

        status = str(row.get("status", "")).lower()
        message_id = row.get("message_id")

        if status == "pending" and message_id:
            pending_ids.append(str(message_id))

    return pending_ids

def save_delivery_results_to_history(
    *,
    db,
    conversation_id: str,
    subject: str,
    body: str,
    severity: str,
    correlation_id: str,
    delivery_attempts: list[dict],
):
    delivery_results = latest_delivery_results(delivery_attempts)

    if "email" in delivery_results:
        email_result = delivery_results.get("email", {}) or {}
        HistoryService.save_email_sent(
            db,
            conversation_id,
            subject,
            body,
            severity,
            correlation_id,
            status=delivery_history_status(email_result),
        )

    if "telegram" in delivery_results:
        telegram_result = delivery_results.get("telegram", {}) or {}
        HistoryService.save_telegram_sent(
            db,
            conversation_id,
            subject,
            telegram_result.get("rendered_body", body),
            severity,
            correlation_id,
            status=delivery_history_status(telegram_result),
        )

    if "sms" in delivery_results:
        sms_result = delivery_results.get("sms") or {}
        sms_per_recipient = (
            sms_result.get("results", [])
            if isinstance(sms_result, dict)
            else []
        )

        HistoryService.save_sms_sent(
            db,
            conversation_id,
            subject,
            body,
            severity,
            correlation_id,
            sms_results=sms_per_recipient,
        )

    return delivery_results