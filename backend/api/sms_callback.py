from fastapi import APIRouter, Request

from backend.infrastructure.audit_logger import get_logs, log_event
from backend.logger import get_logger
from backend.services.history_service import HistoryService
from backend.database import SessionLocal

router = APIRouter()
logger = get_logger(__name__)

ALLOWED_STATUSES = {"delivered", "failed"}


def _find_sms_callback_context(message_id: str) -> dict:
    """
    Find the audit context for an SMS callback message ID.

    Test SMS sends do not create workflow Message rows, but their send_status
    audit log contains the MacroDroid message_id. Matching that ID lets the
    callback write a final delivered/failed audit event for the same correlation.
    """
    for log in reversed(get_logs()):
        metadata = log.get("metadata") or {}

        if metadata.get("channel") != "sms":
            continue

        for row in metadata.get("results", []) or []:
            if not isinstance(row, dict):
                continue

            if str(row.get("message_id")) == str(message_id):
                return {
                    "correlation_id": log.get("correlation_id"),
                    "actor": log.get("actor"),
                    "admin_id": log.get("admin_id"),
                    "recipient": row.get("recipient"),
                }

    return {}

@router.post("/api/sms-callback")
async def sms_callback(req: Request):
    """
    Phase 2 callback: Android / MacroDroid calls this endpoint after actually
    sending (or failing to send) an SMS.

    Expected JSON body:
        {
            "message_id": "<uuid sent in webhook params>",
            "status":     "delivered" | "failed",
            "phone_number": "<optional, for logging>"
        }

    The backend finds the Message row whose external_id == message_id and
    updates its status.  If no row is found (e.g. already timed-out and marked
    failed) the callback is still acknowledged so MacroDroid doesn't retry.
    """
    try:
        data = await req.json()
    except Exception:
        return {"ok": False, "error": "Invalid JSON body"}

    message_id = data.get("message_id")
    status = data.get("status")
    phone = data.get("phone_number", "<unknown>")

    if not message_id:
        logger.warning("SMS callback received without message_id")
        return {"ok": False, "error": "message_id is required"}

    if status not in ALLOWED_STATUSES:
        logger.warning(f"SMS callback: invalid status '{status}' for {message_id}")
        return {"ok": False, "error": f"status must be one of {sorted(ALLOWED_STATUSES)}"}

    db = SessionLocal()
    try:
        found = HistoryService.update_sms_status(
            db,
            message_id=message_id,
            status=status,
        )
        db.commit()

        callback_context = _find_sms_callback_context(message_id)

        if callback_context:
            log_event(
                event_type="send_status",
                status=status,
                metadata={
                    "channel": "sms",
                    "source": "sms_callback",
                    "results": [
                        {
                            "recipient": callback_context.get("recipient") or phone,
                            "status": status,
                            "message_id": message_id,
                        }
                    ],
                },
                correlation_id=callback_context.get("correlation_id"),
                actor=callback_context.get("actor"),
                admin_id=callback_context.get("admin_id"),
            )

        if found:
            logger.info(f"SMS callback: {message_id} ({phone}) -> {status}")
        else:
            # Test SMS sends do not create workflow Message rows, so the audit
            # event above is the final callback record for those sends.
            logger.warning(
                f"SMS callback: no pending row for message_id={message_id} "
                f"(test send or already timed out); status={status}"
            )

        return {"ok": True, "updated": found}

    except Exception as e:
        db.rollback()
        logger.exception(f"SMS callback failed for {message_id}")
        return {"ok": False, "error": str(e)}

    finally:
        db.close()
