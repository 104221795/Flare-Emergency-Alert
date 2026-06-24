from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field
from typing import List
from sqlalchemy.orm import Session

from backend.database import get_db
from backend.agents.distributor_agent import get_distributor_agent
from backend.services.history_service import HistoryService
from backend.logger import get_logger
from backend.models.admin import Admin
from backend.services.auth_service import require_operator_or_admin_dep
from backend.infrastructure.guardrails import validate_dispatch_payload, validate_recipients
logger = get_logger(__name__)

router = APIRouter()


class SmsRequest(BaseModel):
    to: List[str] | None = None
    conversation_id: str | None = None
    subject: str
    message: str
    translations: dict = Field(default_factory=dict)
    severity: str
    correlation_id: str


@router.post("/api/send-sms")
def send_sms_api(
    req: SmsRequest,
    db: Session = Depends(get_db),
    current_user: Admin = Depends(require_operator_or_admin_dep),
):
    """
    Send SMS messages to recipients.
    
    Args:
        req: SmsRequest containing recipients, subject, message, severity, etc.
    
    Returns:
        JSON response with delivery results
    """
    distributor = get_distributor_agent()

    recipients = req.to or []
    validate_dispatch_payload(
        subject=req.subject,
        body=req.message,
        severity=req.severity,
        translations=req.translations,
    )

    validate_recipients({"sms": recipients})
    if not recipients:
        raise HTTPException(
            status_code=400,
            detail="No SMS recipients provided"
        )

    result = distributor.send(
        platforms=["sms"],
        recipients={"sms": recipients},
        subject=req.subject,
        body=req.message,
        translations=req.translations,
        correlation_id=req.correlation_id,
        actor=current_user.username,
        admin_id=current_user.id,
    )

    if not result or not result.get("ok"):
        raise HTTPException(
            status_code=500,
            detail=result.get("error", "SMS send failed") if result else "Workflow returned no response"
        )

    sms_result = result.get("results", {}).get("sms", {})

    if not sms_result or not sms_result.get("ok"):
        raise HTTPException(
            status_code=500,
            detail=sms_result.get("error", "SMS send failed") if sms_result else "Workflow returned no SMS result"
        )

    try:
        if req.conversation_id:
            sms_results = sms_result.get("results", []) if isinstance(sms_result, dict) else []
            HistoryService.save_sms_sent(
                db,
                req.conversation_id,
                req.subject,
                req.message,
                req.severity,
                req.correlation_id,
                sms_results=sms_results,
            )
            db.commit()

        logger.info("SMS message sent successfully")

        return {
            "ok": sms_result.get("ok", True),
            "delivery_results": sms_result.get("results", []),
            "success_count": sms_result.get("success_count", 0),
            "failure_count": sms_result.get("failure_count", 0),
            "channel": "sms"
        }

    except Exception as e:
        db.rollback()

        logger.exception("send_sms_api failed")

        raise HTTPException(
            status_code=500,
            detail=f"SMS send failed: {str(e)}"
        )
