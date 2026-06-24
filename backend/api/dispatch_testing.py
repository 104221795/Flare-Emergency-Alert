from typing import List

from fastapi import APIRouter, HTTPException, Depends
from pydantic import BaseModel, Field

from backend.models.admin import Admin
from backend.services.auth_service import require_operator_or_admin_dep

from backend.agents.distributor_agent import get_distributor_agent
from backend.infrastructure.audit_logger import get_logs
from backend.config import TEST_EMAIL, TEST_SMS_PHONE
from backend.infrastructure.guardrails import validate_dispatch_payload, validate_recipients

router = APIRouter(prefix="/api/test", tags=["test-dispatch"])


class SendTestRequest(BaseModel):
    to: List[str] = Field(default_factory=list)
    subject: str
    message: str
    translations: dict = Field(default_factory=dict)
    severity: str = "Low"
    correlation_id: str

FINAL_SMS_STATUSES = {"delivered", "failed"}


def get_latest_test_sms_status(correlation_id: str) -> dict:
    """
    Return the latest SMS audit status for a test-send correlation ID.

    Test SMS sends do not create workflow Message rows. Their callback result is
    tracked through audit logs written by /api/sms-callback.
    """
    for log in reversed(get_logs(correlation_id=correlation_id)):
        metadata = log.get("metadata") or {}

        if log.get("event_type") != "send_status":
            continue

        if metadata.get("channel") != "sms":
            continue

        results = metadata.get("results") or []
        status = str(log.get("status") or "").lower()

        return {
            "correlation_id": correlation_id,
            "status": status or "unknown",
            "results": results,
            "source": metadata.get("source"),
            "is_final": (
                status in FINAL_SMS_STATUSES
                or any(
                    str(row.get("status") or "").lower() in FINAL_SMS_STATUSES
                    for row in results
                    if isinstance(row, dict)
                )
            ),
        }

    return {
        "correlation_id": correlation_id,
        "status": "unknown",
        "results": [],
        "source": None,
        "is_final": False,
    }

@router.post("/email")
def send_test_email(
    req: SendTestRequest,
    current_user: Admin = Depends(require_operator_or_admin_dep),
):
    recipients = req.to or ([TEST_EMAIL] if TEST_EMAIL else [])

    if not recipients:
        raise HTTPException(
            status_code=400,
            detail="No recipients provided and TEST_EMAIL not configured",
        )
    validate_dispatch_payload(
        subject=req.subject,
        body=req.message,
        severity=req.severity,
        translations=req.translations,
    )
    validate_recipients({"email": recipients})

    distributor = get_distributor_agent()

    kwargs = {}

    if isinstance(current_user, Admin):
        kwargs["actor"] = current_user.username
        kwargs["admin_id"] = current_user.id

    result = distributor.send(
        platforms=["email"],
        recipients={"email": recipients},
        subject=req.subject,
        body=req.message,
        translations=req.translations,
        correlation_id=req.correlation_id,
        **kwargs,
    )

    email_result = result.get("results", {}).get("email", {})

    if not email_result.get("ok"):
        raise HTTPException(
            status_code=500,
            detail=email_result.get("error", "Test email failed"),
        )

    return {
        "ok": True,
        "last_delivery": result,
        "results": email_result.get("results", []),
    }

@router.post("/sms")
def send_test_sms(
    req: SendTestRequest,
    current_user: Admin = Depends(require_operator_or_admin_dep),
):
    recipients = req.to or ([TEST_SMS_PHONE] if TEST_SMS_PHONE else [])

    if not recipients:
        raise HTTPException(
            status_code=400,
            detail="No SMS recipients provided and TEST_SMS_PHONE not configured",
        )
    validate_dispatch_payload(
        subject=req.subject,
        body=req.message,
        severity=req.severity,
        translations=req.translations,
    )
    validate_recipients({"sms": recipients})
    distributor = get_distributor_agent()
    
    kwargs = {}

    if isinstance(current_user, Admin):
        kwargs["actor"] = current_user.username
        kwargs["admin_id"] = current_user.id

    result = distributor.send(
        platforms=["sms"],
        recipients={"sms": recipients},
        subject=req.subject,
        body=req.message,
        translations=req.translations,
        correlation_id=req.correlation_id,
        **kwargs,
    )

    sms_result = result.get("results", {}).get("sms", {})

    if not sms_result.get("ok"):
        raise HTTPException(
            status_code=500,
            detail=sms_result.get("error", "Test SMS failed"),
        )

    return {
        "ok": True,
        "last_delivery": result,
        "results": sms_result.get("results", []),
    }

@router.get("/sms/status/{correlation_id}")
def get_test_sms_status(
    correlation_id: str,
    current_user: Admin = Depends(require_operator_or_admin_dep),
):
    """Return the latest callback status for an admin test SMS send."""
    return get_latest_test_sms_status(correlation_id)

@router.post("/telegram")
def send_test_telegram(
    req: SendTestRequest,
    current_user: Admin = Depends(require_operator_or_admin_dep),
):
    distributor = get_distributor_agent()
    validate_dispatch_payload(
        subject=req.subject,
        body=req.message,
        severity=req.severity,
        translations=req.translations,
    )
    
    validate_recipients({"telegram": req.to or []})
    kwargs = {}

    if isinstance(current_user, Admin):
        kwargs["actor"] = current_user.username
        kwargs["admin_id"] = current_user.id
     
    result = distributor.send(
        platforms=["telegram"],
        recipients={"telegram": req.to or []},
        subject=req.subject,
        body=req.message,
        translations=req.translations,
        correlation_id=req.correlation_id,
        **kwargs,
    )

    telegram_result = result.get("results", {}).get("telegram", {})

    if not telegram_result.get("ok"):
        raise HTTPException(
            status_code=500,
            detail=telegram_result.get("error", "Test Telegram failed"),
        )

    return {
        "ok": True,
        "last_delivery": result,
        "results": telegram_result.get("results", []),
    }