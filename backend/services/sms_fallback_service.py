import asyncio

from backend.config import DISPATCH_PRIORITY, SMS_CALLBACK_TIMEOUT_SECONDS
from backend.database import SessionLocal
from backend.graphs.dispatch_graph import build_dispatch_graph
from backend.infrastructure.audit_logger import get_logs
from backend.logger import get_logger
from backend.models.message import Message
from backend.services.audit_log_service import save_audit_log
from backend.services.delivery_result_service import save_delivery_results_to_history
from backend.services.history_service import utc_now
from backend.workflows.graph_runner import run_graph_workflow

logger = get_logger(__name__)

FINAL_SMS_CALLBACK_STATUSES = {"delivered", "failed"}


def attempted_platforms_for_correlation(correlation_id: str) -> set[str]:
    attempted = set()

    for log in get_logs(correlation_id=correlation_id):
        if log.get("event_type") not in {"send_attempt", "send_status"}:
            continue

        metadata = log.get("metadata", {}) or {}
        channel = metadata.get("channel")

        if isinstance(channel, str) and channel.strip():
            attempted.add(channel.strip().lower())

    return attempted

def sms_callback_statuses_for_correlation(correlation_id: str) -> dict[str, str]:
    """
    Return final SMS callback statuses keyed by MacroDroid message ID
    """
    statuses = {}

    for log in get_logs(correlation_id=correlation_id):
        if log.get("event_type") != "send_status":
            continue

        metadata = log.get("metadata", {}) or {}

        if metadata.get("channel") != "sms":
            continue

        if metadata.get("source") != "sms_callback":
            continue

        for row in metadata.get("results", []) or []:
            if not isinstance(row, dict):
                continue

            message_id = row.get("message_id")
            status = str(row.get("status") or "").lower().strip()

            if message_id and status in FINAL_SMS_CALLBACK_STATUSES:
                statuses[str(message_id)] = status

    return statuses

def choose_sms_fallback_platform(
    *,
    recipients: dict,
    correlation_id: str,
) -> tuple[str | None, dict]:
    attempted_platforms = attempted_platforms_for_correlation(correlation_id)

    fallback_recipients = {
        platform: recipient_list
        for platform, recipient_list in (recipients or {}).items()
        if platform != "sms" and recipient_list
    }

    ordered_fallback_platforms = [
        platform
        for platform in DISPATCH_PRIORITY
        if (
            platform != "sms"
            and platform not in attempted_platforms
            and fallback_recipients.get(platform)
        )
    ]

    for platform in fallback_recipients:
        normalized_platform = str(platform).lower()

        if normalized_platform == "sms":
            continue

        if normalized_platform in attempted_platforms:
            continue

        if normalized_platform not in ordered_fallback_platforms:
            ordered_fallback_platforms.append(normalized_platform)

    if not ordered_fallback_platforms:
        return None, fallback_recipients

    return ordered_fallback_platforms[0], fallback_recipients


async def timeout_pending_sms(
    message_ids: list[str],
    *,
    subject: str,
    body: str,
    severity: str,
    translations: dict,
    recipients: dict,
    correlation_id: str,
    actor: str,
    admin_id: int,
    conversation_id: str | None = None,
    delay: float = SMS_CALLBACK_TIMEOUT_SECONDS,
):
    await asyncio.sleep(delay)

    db = SessionLocal()

    try:
        now = utc_now()

        callback_statuses = sms_callback_statuses_for_correlation(correlation_id)

        callback_matched_ids = [
            message_id
            for message_id in message_ids
            if callback_statuses.get(str(message_id)) in FINAL_SMS_CALLBACK_STATUSES
        ]

        if callback_matched_ids:
            pending_messages = (
                db.query(Message)
                .filter(
                    Message.external_id.in_(callback_matched_ids),
                    Message.status == "pending",
                )
                .all()
            )

            for message in pending_messages:
                message.status = callback_statuses.get(str(message.external_id))
                message.updated_at = now

            db.flush()

        timeout_candidate_ids = [
            message_id
            for message_id in message_ids
            if str(message_id) not in set(callback_matched_ids)
        ]

        updated_count = 0

        if timeout_candidate_ids:
            updated_count = (
                db.query(Message)
                .filter(
                    Message.external_id.in_(timeout_candidate_ids),
                    Message.status == "pending",
                )
                .update(
                    {
                        Message.status: "failed",
                        Message.updated_at: now,
                    },
                    synchronize_session=False,
                )
            )

        failed_messages = (
            db.query(
                Message.external_id,
                Message.body,
            )
            .filter(
                Message.external_id.in_(message_ids),
                Message.status == "failed",
            )
            .all()
        )

        if not failed_messages:
            return

        failure_reason = (
            f"No Android callback within {delay}s"
            if updated_count
            else "Android callback reported SMS failure"
        )

        save_audit_log(
            db=db,
            correlation_id=correlation_id,
            event_type="send_status",
            status="failed",
            actor=actor,
            admin_id=admin_id,
            metadata={
                "channel": "sms",
                "results": [
                    {
                        "recipient": body_value,
                        "status": "failed",
                        "message_id": external_id,
                        "error": failure_reason,
                    }
                    for external_id, body_value in failed_messages
                ],
            },
        )

        db.commit()

        await trigger_sms_fallback(
            subject=subject,
            body=body,
            severity=severity,
            translations=translations,
            recipients=recipients,
            correlation_id=correlation_id,
            conversation_id=conversation_id,
            actor=actor,
            admin_id=admin_id,
        )

        logger.warning(
            "SMS fallback check: %s SMS message(s) failed; "
            "timeout-updated=%s; message_ids=%s",
            len(failed_messages),
            updated_count,
            message_ids,
        )

    except Exception:
        db.rollback()
        logger.exception("SMS timeout task failed")

    finally:
        db.close()


async def trigger_sms_fallback(
    *,
    subject: str,
    body: str,
    severity: str,
    translations: dict,
    recipients: dict,
    correlation_id: str,
    actor: str,
    admin_id: int,
    conversation_id: str | None = None,
):
    first_fallback_platform, fallback_recipients = choose_sms_fallback_platform(
        recipients=recipients,
        correlation_id=correlation_id,
    )

    if not first_fallback_platform:
        logger.warning(
            "SMS fallback skipped: no alternative recipients available"
        )
        return

    logger.warning(
        "Triggering automatic fallback after SMS failure: %s",
        first_fallback_platform,
    )

    try:
        graph = build_dispatch_graph()

        result = run_graph_workflow(
            graph,
            {
                "subject": subject,
                "body": body,
                "severity": severity,
                "translations": translations,
                "platforms": [first_fallback_platform],
                "recipients": fallback_recipients,
                "correlation_id": correlation_id,
                "retry_counts": {},
                "fallback_history": ["sms"],
                "delivery_attempts": [],
                "planned_platforms": ["sms"],
                "actor": actor,
                "admin_id": admin_id,
            },
            run_name="sms_fallback_dispatch_graph",
            metadata={
                "workflow": "dispatch",
                "fallback_from": "sms",
                "correlation_id": correlation_id,
            },
        )

        logger.warning(
            "Fallback dispatch completed for correlation_id=%s",
            correlation_id,
        )

        if not conversation_id:
            return

        db = SessionLocal()

        try:
            save_delivery_results_to_history(
                db=db,
                conversation_id=conversation_id,
                subject=subject,
                body=body,
                severity=severity,
                correlation_id=correlation_id,
                delivery_attempts=result.get("delivery_attempts", []) or [],
            )

            db.commit()

        except Exception:
            db.rollback()
            logger.exception("Failed to persist fallback conversation messages")

        finally:
            db.close()

    except Exception:
        logger.exception("Automatic SMS fallback dispatch failed")