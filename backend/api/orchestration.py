import uuid

from fastapi import APIRouter, BackgroundTasks, Depends, HTTPException
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session

from backend.config import (
    AI_MAX_DRAFT_DETAILS_LENGTH,
    AI_MAX_TRANSLATION_BODY_LENGTH,
    AI_MAX_TRANSLATION_SUBJECT_LENGTH,
    DUPLICATE_SEND_PROTECTION_ENABLED,
    EMAIL_COST_PER_MESSAGE,
    MACRODROID_WEBHOOK_URL,
    MOCK_SMS_DELIVERY,
    SMS_CALLBACK_TIMEOUT_SECONDS,
    TELEGRAM_BOT_TOKEN,
    TELEGRAM_CHAT_ID,
    TELEGRAM_COST_PER_BROADCAST,
    TRANSLATION_CONFIDENCE_THRESHOLD,
)
from backend.database import get_db
from backend.graphs.dispatch_graph import build_dispatch_graph
from backend.graphs.drafting_graph import build_drafting_graph
from backend.graphs.translation_graph import translate_alert_workflow
from backend.infrastructure.audit_logger import get_logs
from backend.infrastructure.guardrails import (
    validate_dispatch_payload,
    validate_generated_alert,
    validate_languages,
    validate_platforms,
    validate_recipients,
    validate_text_input,
)
from backend.logger import get_logger
from backend.models.admin import Admin
from backend.models.conversation import Conversation
from backend.services.audit_log_service import save_audit_log
from backend.services.delivery_result_service import (
    pending_sms_message_ids,
    save_delivery_results_to_history,
)
from backend.services.diff_service import build_diff
from backend.services.history_service import HistoryService
from backend.services.recipient_service import (
    get_all_recipient_emails,
    get_all_recipient_phones,
    get_filtered_recipient_emails,
    get_filtered_recipient_phones,
)
from backend.services.auth_service import require_operator_or_admin_dep
from backend.services.sms_fallback_service import timeout_pending_sms
from backend.services.template_service import get_template
from backend.workflows.graph_runner import run_graph_workflow


logger = get_logger(__name__)
router = APIRouter()

# Keep SMS finalization slightly ahead of the frontend's polling window.
SMS_STATUS_REFRESH_BUFFER_SECONDS = 2


def _conversation_lookup_id(conversation_id: str):
    try:
        return uuid.UUID(str(conversation_id))
    except (TypeError, ValueError):
        return conversation_id

def _sms_status_timeout_delay() -> int:
    """Return SMS timeout delay that can be observed within the UI polling window."""
    return max(
        1,
        SMS_CALLBACK_TIMEOUT_SECONDS - SMS_STATUS_REFRESH_BUFFER_SECONDS,
    )


# DraftRequest defines the request body for the drafting orchestration endpoint.
class DraftRequest(BaseModel):
    details: str
    incident_type: str = "General Urgent Notice"
    languages: list[str] = Field(default_factory=lambda: ["vi"])
    recipient_scope: str = "all"

class TranslationRequest(BaseModel):
    conversation_id: str | None = None
    correlation_id: str
    subject: str
    body: str
    languages: list[str] = Field(default_factory=list)

class DispatchRequest(BaseModel):
    conversation_id: str | None = None
    subject: str
    body: str
    severity: str
    translations: dict = Field(default_factory=dict)
    correlation_id: str
    planned_platforms: list[str] = Field(default_factory=list)
    recipient_scope: str = "all"
    confirmation_text: str | None = None

def _build_email_preview(body: str, translations: dict) -> str:
    rendered = body

    if translations:
        rendered += "\n\n" + "=" * 40 + "\n"
        rendered += "Translated Versions\n"
        rendered += "=" * 40 + "\n"

        for lang, content in translations.items():
            rendered += f"\n[{lang.upper()}]\n"

            if content.get("subject"):
                rendered += f"Subject: {content['subject']}\n"

            rendered += f"{content.get('body', '')}\n"

    return rendered


def _build_telegram_preview(body: str, translations: dict) -> str:
    rendered = body

    if translations:
        for lang, content in translations.items():
            translated = content.get("body", "").strip()

            if translated:
                rendered += f"\n\n--- {lang.upper()} ---\n{translated}"

    return rendered


def _requires_typed_dispatch_confirmation(severity: str) -> bool:
    return str(severity or "").strip() in {"High", "Critical"}

def _resolve_available_platforms(db: Session) -> list[str]:
    platforms = []

    if get_all_recipient_emails(db):
        platforms.append("email")

    if (MOCK_SMS_DELIVERY or MACRODROID_WEBHOOK_URL) and get_all_recipient_phones(db):
        platforms.append("sms")

    if TELEGRAM_BOT_TOKEN and TELEGRAM_CHAT_ID:
        platforms.append("telegram")

    return platforms

def _resolve_scoped_emails(
    db: Session,
    scope: str
) -> list[str]:
    if not scope or scope == "all":
        return get_all_recipient_emails(db)

    return get_filtered_recipient_emails(
        db,
        scope
    )

def _resolve_scoped_phones(
    db: Session,
    scope: str
) -> list[str]:
    if not scope or scope == "all":
        return get_all_recipient_phones(db)

    return get_filtered_recipient_phones(
        db,
        scope
    )

@router.get("/api/platforms/available")
def get_available_platforms(
    db: Session = Depends(get_db),
    current_user: Admin = Depends(require_operator_or_admin_dep),
):
    """Return dispatch platforms currently usable from configured providers and recipients."""
    available = _resolve_available_platforms(db)

    planned_platforms = (
        available[:1] if available else []
    )

    fallback_platforms = (
        available[1:] if len(available) > 1 else []
    )

    return {
        "planned_platforms": planned_platforms,
        "fallback_platforms": fallback_platforms,
        "available_platforms": available,
    }

@router.post("/api/orchestrate/draft")
def orchestrate_draft(
    req: DraftRequest,
    db: Session = Depends(get_db),
    current_user: Admin = Depends(require_operator_or_admin_dep),
):
    """Create an alert workflow and generate the first reviewed draft."""
    actor = current_user.username
    admin_id = current_user.id
    req.details = validate_text_input(
        req.details,
        "incident details",
        AI_MAX_DRAFT_DETAILS_LENGTH,
    )

    req.incident_type = validate_text_input(
        req.incident_type,
        "incident type",
        120,
    )

    req.languages = validate_languages(req.languages)
    graph = build_drafting_graph()

    correlation_id = str(uuid.uuid4())
    email_recipients = _resolve_scoped_emails(
        db,
        req.recipient_scope
    )

    email_count = len(email_recipients)
    telegram_count = 1 if (
        TELEGRAM_BOT_TOKEN and TELEGRAM_CHAT_ID
    ) else 0

    estimated_email_cost = (
        email_count * EMAIL_COST_PER_MESSAGE
    )

    estimated_telegram_cost = (
        telegram_count *
        TELEGRAM_COST_PER_BROADCAST
    )

    estimated_total_cost = (
        estimated_email_cost +
        estimated_telegram_cost
    )

    available_platforms = _resolve_available_platforms(db)

    try:
        result = run_graph_workflow(
            graph,
            {
                "incident_type": req.incident_type,
                "details": req.details,
                "languages": req.languages,
                "email_recipient_count": len(email_recipients),
                "correlation_id": correlation_id,
                "actor": current_user.username,
                "admin_id": admin_id,
            },
            run_name="drafting_graph",
            metadata={
                "workflow": "drafting",
                "correlation_id": correlation_id,
            },
        )
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))

    template_text = get_template(
        req.incident_type
    )

    template_review = build_diff(
        template_text,
        result.get("body", "")
    )

    if "subject" not in result or "body" not in result:
        validate_generated_alert(
            subject=result.get("subject"),
            body=result.get("body"),
            severity=result.get("severity", "Medium"),
        )

        raise HTTPException(
            status_code=500,
            detail="Draft graph did not return draft content",
        )

    try:
        conversation_id = HistoryService.create_conversation(db)
        conversation = (
            db.query(Conversation)
            .filter(Conversation.id == conversation_id)
            .first()
        )

        if conversation:
            conversation.status = "draft_ready"
        HistoryService.save_user_message(
            db,
            conversation_id,
            req.details,
            "unknown",
        )

        HistoryService.save_draft(
            db,
            conversation_id,
            result["subject"],
            result["body"],
            result.get("severity", "Medium"),
            correlation_id,
        )

        db.commit()

        monitor_result = result.get("monitor", {}) or {}

        actions = monitor_result.get("actions", []) or []

        needs_draft_review = bool(
            result.get("hitl_required")
            or result.get("severity") in {"High", "Critical"}
            or any(a.get("action") == "review_draft" for a in actions)
        )

        needs_translation_review = any(
            a.get("action") in {"review_translation", "retry_translation"}
            for a in actions
        )

        planned_platforms = result.get("planned_platforms") or []

        fallback_platforms = []

        for platform in available_platforms:
            if platform not in planned_platforms:
                fallback_platforms.append(platform)

        if not planned_platforms:
            planned_platforms = available_platforms[:1]
            fallback_platforms = available_platforms[1:]

        return {
            "conversation_id": str(conversation_id),
            "correlation_id": correlation_id,
            "severity": result.get("severity", "Medium"),
            "draft_status": result.get("draft_status", "unknown"),
            "drafter_attempts": result.get("drafter_attempts", 0),
            "subject": result.get("subject"),
            "body": result.get("body"),
            "translations": {},
            "translation_status": "pending",
            "planned_platforms": planned_platforms,
            "fallback_platforms": fallback_platforms,
            "needs_draft_review": needs_draft_review,
            "hitl_reasons": result.get("hitl_reasons", []),
            "needs_translation_review": needs_translation_review,
            "template_review": {
                "template_name": req.incident_type,
                "template_body": template_text,
                **template_review,
            },
            "monitor": monitor_result,
            "metrics": monitor_result.get("metrics"),
            "dispatch_estimate": {
                "total_recipients":
                    email_count,

                "email_count":
                    email_count,

                "telegram_count":
                    telegram_count,

                "estimated_email_cost":
                    round(
                        estimated_email_cost,
                        2
                    ),

                "estimated_telegram_cost":
                    round(
                        estimated_telegram_cost,
                        2
                    ),

                "estimated_total_cost":
                    round(
                        estimated_total_cost,
                        2
                    ),
            },
            "previews": {
                "email": {
                    "subject": result.get("subject"),
                    "body": _build_email_preview(
                        result.get("body", ""),
                        result.get("translations", {}),
                    ),
                },
                "telegram": {
                    "subject": result.get("subject"),
                    "body": _build_telegram_preview(
                        result.get("body", ""),
                        result.get("translations", {}),
                    ),
                },
            },
        }

    except Exception:
        db.rollback()
        raise
class ApproveConversationRequest(BaseModel):
    conversation_id: str
    correlation_id: str

@router.post("/api/orchestrate/approve")
def approve_conversation_for_send(
    req: ApproveConversationRequest,
    db: Session = Depends(get_db),
    current_user: Admin = Depends(require_operator_or_admin_dep),
):
    """Mark a reviewed alert workflow as approved for dispatch."""
    conversation_id = _conversation_lookup_id(req.conversation_id)
    conversation = (
        db.query(Conversation)
        .filter(Conversation.id == conversation_id)
        .first()
    )

    if not conversation:
        raise HTTPException(
            status_code=404,
            detail="Conversation not found",
        )

    if conversation.status == "sent":
        raise HTTPException(
            status_code=409,
            detail="Conversation has already been sent.",
        )

    if conversation.status == "cancelled":
        raise HTTPException(
            status_code=409,
            detail="Cancelled conversation cannot be approved.",
        )

    conversation.status = "approved"
    db.commit()

    save_audit_log(
        db=db,
        correlation_id=req.correlation_id,
        event_type="conversation_approved",
        status="success",
        actor=current_user.username,
        admin_id=current_user.id,
        metadata={
            "conversation_id": str(conversation.id),
            "approved_by": current_user.username,
        },
    )

    return {
        "ok": True,
        "conversation_id": str(conversation.id),
        "status": conversation.status,
    }
@router.post("/api/orchestrate/translate")
def orchestrate_translate(
    req: TranslationRequest,
    db: Session = Depends(get_db),
    current_user: Admin = Depends(require_operator_or_admin_dep),
):
    """Translate a reviewed alert draft and persist translation review data."""
    actor = current_user.username
    admin_id = current_user.id
    req.subject = validate_text_input(
        req.subject,
        "Translation subject",
        AI_MAX_TRANSLATION_SUBJECT_LENGTH,
    )

    req.body = validate_text_input(
        req.body,
        "Translation body",
        AI_MAX_TRANSLATION_BODY_LENGTH,
    )

    req.languages = validate_languages(req.languages)
    try:
        result = translate_alert_workflow(
            subject=req.subject,
            body=req.body,
            languages=req.languages,
            correlation_id=req.correlation_id,
            actor=actor,
            admin_id=admin_id,
        )

        save_audit_log(
            db=db,
            correlation_id=req.correlation_id,
            event_type="translation",
            status=result.get("status", "failed"),
            actor=actor,
            admin_id=admin_id,
            metadata={
                "languages": req.languages,
            },
        )

        if req.conversation_id:
            conversation_id = _conversation_lookup_id(req.conversation_id)
            HistoryService.save_translation(
                db,
                conversation_id,
                result.get("translations", {}),
                result.get("similarity_scores", {}),
                result.get("confidence_score", 0.0),
                result.get("flagged", False),
                req.correlation_id,
                agent_name="translator_agent",
                agent_type="translator",
            )

            conversation = (
                db.query(Conversation)
                .filter(Conversation.id == conversation_id)
                .first()
            )

            if conversation and result.get("status") == "success":
                conversation.status = "translation_ready"

            db.commit()

        monitor_result = result.get("monitor", {}) or {}

        return {
            "translations": result.get("translations", {}),
            "translation_status": result.get("status", "failed"),
            "confidence_score": result.get("confidence_score", 0.0),
            "similarity_scores": result.get("similarity_scores", {}),
            "numeric_mismatches": result.get("numeric_mismatches", {}),
            "failed_languages": result.get("failed_languages", []),
            "needs_translation_review": (
                result.get("status") != "success"
                or bool(result.get("flagged"))
                or result.get("confidence_score", 0.0) < TRANSLATION_CONFIDENCE_THRESHOLD
            ),
            "monitor": monitor_result,
            "metrics": monitor_result.get("metrics"),
        }

    except ValueError as e:
        db.rollback()
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        db.rollback()

        logger.error(
            "Translation orchestration failed | correlation_id=%s",
            req.correlation_id,
            exc_info=True,
        )

        raise HTTPException(
            status_code=500,
            detail="Translation failed due to an internal service error. Please retry or contact support if the issue persists."
        )

@router.post("/api/orchestrate/send")
def orchestrate_send(
    req: DispatchRequest,
    background_tasks: BackgroundTasks,
    db: Session = Depends(get_db),
    current_user: Admin = Depends(require_operator_or_admin_dep),
):
    """Dispatch an approved alert workflow through selected delivery platforms."""
    actor = current_user.username
    admin_id = current_user.id
    if not req.conversation_id:
        raise HTTPException(
            status_code=400,
            detail="Alert must be generated and reviewed before dispatch.",
        )

    conversation_id = _conversation_lookup_id(req.conversation_id)
    conversation_for_send = (
        db.query(Conversation)
        .filter(Conversation.id == conversation_id)
        .first()
    )

    if not conversation_for_send:
        raise HTTPException(
            status_code=404,
            detail="Conversation not found",
        )

    if conversation_for_send.status == "sent":
        raise HTTPException(
            status_code=409,
            detail="Conversation has already been sent.",
        )

    if conversation_for_send.status != "approved":
        raise HTTPException(
            status_code=400,
            detail="Alert must be generated and reviewed before dispatch.",
        )

    if (
        _requires_typed_dispatch_confirmation(req.severity)
        and req.confirmation_text != "SEND"
    ):
        raise HTTPException(
            status_code=400,
            detail="High or Critical dispatch requires typed SEND confirmation.",
        )

    graph = build_dispatch_graph()
    validate_dispatch_payload(
        subject=req.subject,
        body=req.body,
        severity=req.severity,
        translations=req.translations,
    )

    req.planned_platforms = validate_platforms(req.planned_platforms)
    email_recipients = _resolve_scoped_emails(
        db,
        req.recipient_scope
    )

    sms_recipients = _resolve_scoped_phones(
        db,
        req.recipient_scope
    )

    telegram_available = bool(
        TELEGRAM_BOT_TOKEN and TELEGRAM_CHAT_ID
    )

    sms_available = bool(
        (MOCK_SMS_DELIVERY or MACRODROID_WEBHOOK_URL) and sms_recipients
    )

    recipients = {}
    platforms = []

    if email_recipients:
        recipients["email"] = email_recipients

        if "email" in req.planned_platforms:
            platforms.append("email")

    if sms_available:
        recipients["sms"] = sms_recipients

        if "sms" in req.planned_platforms:
            platforms.append("sms")

    if telegram_available:
        recipients["telegram"] = [TELEGRAM_CHAT_ID]

        if "telegram" in req.planned_platforms:
            platforms.append("telegram")

    if not platforms:
        validate_recipients(recipients)
        raise HTTPException(
            status_code=400,
            detail="No usable recipients/platforms available for dispatch",
        )

    validate_recipients(recipients)


    if DUPLICATE_SEND_PROTECTION_ENABLED:
        previous_logs = get_logs(correlation_id=req.correlation_id)

        already_sent = any(
            log.get("event_type") == "dispatch"
            and log.get("status") == "success"
            for log in previous_logs
        )

        if already_sent:
            raise HTTPException(
                status_code=409,
                detail="This alert has already been dispatched. Duplicate sending is blocked.",
            )

    result = run_graph_workflow(
        graph,
        {
            "subject": req.subject,
            "body": req.body,
            "severity": req.severity,
            "translations": req.translations,
            "platforms": platforms,
            "planned_platforms": req.planned_platforms,
            "recipients": recipients,
            "correlation_id": req.correlation_id,
            "retry_counts": {},
            "fallback_history": [],
            "delivery_attempts": [],
            "actor": current_user.username,
            "admin_id": admin_id,
        },
        run_name="dispatch_graph",
        metadata={
            "workflow": "dispatch",
            "correlation_id": req.correlation_id,
            "platforms": platforms,
        },
    )
    
    delivery_attempts = result.get("delivery_attempts", []) or []
    final_delivery = result.get("last_delivery", {}) or {}

    save_audit_log(
        db=db,
        correlation_id=req.correlation_id,
        event_type="dispatch",
        status="success" if final_delivery.get("ok") else "failed",
        actor=actor,
        admin_id=admin_id,
        metadata={
            "platforms": platforms,
            "recipients": recipients,
            "delivery_attempts": result.get("delivery_attempts", []),
        },
    )

    try:
        if req.conversation_id:
            delivery_results = save_delivery_results_to_history(
                db=db,
                conversation_id=conversation_id,
                subject=req.subject,
                body=req.body,
                severity=req.severity,
                correlation_id=req.correlation_id,
                delivery_attempts=result.get("delivery_attempts", []) or [],
            )

            pending_ids = pending_sms_message_ids(delivery_results)

            if pending_ids:
                background_tasks.add_task(
                    timeout_pending_sms,
                    pending_ids,
                    subject=req.subject,
                    body=req.body,
                    severity=req.severity,
                    translations=req.translations,
                    recipients=recipients,
                    correlation_id=req.correlation_id,
                    conversation_id=conversation_id,
                    actor=actor,
                    admin_id=admin_id,
                    delay=_sms_status_timeout_delay(),
                )
                
        conversation_for_send.status = (
            "sent"
            if final_delivery.get("ok")
            else "send_failed"
        )

        if hasattr(db, "commit"):
            db.commit()

        return {
            "ok": final_delivery.get("ok", False),
            "planned_platforms": platforms,
            "last_delivery": final_delivery,
            "delivery_attempts": delivery_attempts,
            "monitor": result.get("monitor"),
            "metrics": result.get("monitor", {}).get("metrics"),
        }

    except Exception:
        db.rollback()
        raise
