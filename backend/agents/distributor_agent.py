from typing import Dict, List, Optional, Any
from enum import Enum
from datetime import datetime, timezone

from backend.logger import get_logger
from backend.infrastructure.audit_logger import log_event
from backend.services.email_service import send_email_message
from backend.services.telegram_service import send_telegram_message
from backend.services.sms_service import send_sms_message

logger = get_logger(__name__)


class Platform(Enum):
    EMAIL = "email"
    SMS = "sms"
    TELEGRAM = "telegram"


class DistributorAgent:
    def __init__(self):
        logger.info("DistributorAgent initialized")

    def send(
        self,
        platforms: List[str],
        recipients: Dict[str, List[str]],
        subject: str,
        body: str,
        translations: Optional[Dict[str, Dict[str, str]]] = None,
        **kwargs,
    ) -> Dict[str, Any]:
        if not platforms:
            return {
                "ok": False,
                "error": "No delivery platforms specified",
                "results": {},
                "failed_platforms": [],
            }

        if not recipients:
            return {
                "ok": False,
                "error": "No recipients specified",
                "results": {},
                "failed_platforms": [],
            }

        normalized_recipients = {
            key.lower(): value
            for key, value in recipients.items()
        }

        unique_platforms = []

        for platform in platforms:
            lowered = platform.lower().strip()

            if lowered and lowered not in unique_platforms:
                unique_platforms.append(lowered)

        results = {}
        failed_platforms = []

        for platform_name in unique_platforms:
            result = self._send_single_platform(
                platform_name=platform_name,
                normalized_recipients=normalized_recipients,
                subject=subject,
                body=body,
                translations=translations,
                **kwargs,
            )

            results[platform_name] = result

            if not result.get("ok"):
                failed_platforms.append(platform_name)

        all_success = len(failed_platforms) == 0
        partial_success = 0 < len(failed_platforms) < len(unique_platforms)

        return {
            "ok": all_success,
            "status": (
                "success"
                if all_success
                else "partial_failure"
                if partial_success
                else "failed"
            ),
            "results": results,
            "failed_platforms": failed_platforms,
        }

    def send_email_only(
        self,
        recipients: List[str],
        subject: str,
        body: str,
        translations: Optional[Dict[str, Dict[str, str]]] = None,
        **kwargs,
    ) -> Dict[str, Any]:
        return self.send(
            platforms=["email"],
            recipients={"email": recipients},
            subject=subject,
            body=body,
            translations=translations,
            **kwargs,
        )
    
    def send_sms_only(
        self,
        recipients: List[str],
        subject: str,
        body: str,
        translations: Optional[Dict[str, Dict[str, str]]] = None,
        **kwargs
    ) -> Dict[str, Any]:
        """
        Convenience method for SMS-only distribution.

        Args:
            recipients: List of phone numbers (e.g., ["+84903482358"])
            subject: SMS subject/title (used as prefix)
            body: SMS body/content
            translations: Optional translations (not recommended for SMS due to length)

        Returns:
            Direct result from SMS handler
        """
        return self.send(
            platforms=["sms"],
            recipients={"sms": recipients},
            subject=subject,
            body=body,
            translations=translations,
            **kwargs
        )
    
    def _send_single_platform(
        self,
        platform_name: str,
        normalized_recipients: Dict[str, List[str]],
        subject: str,
        body: str,
        translations: Optional[Dict[str, Dict[str, str]]],
        **kwargs,
    ) -> Dict[str, Any]:
        correlation_id = kwargs.get("correlation_id")
        actor = kwargs.get("actor")
        admin_id = kwargs.get("admin_id")

        if not subject or not subject.strip():
            return {
                "ok": False,
                "channel": platform_name,
                "platform": platform_name,
                "results": [],
                "error": "Missing subject",
                "created_at": datetime.now(timezone.utc).isoformat(),
            }

        if not body or not body.strip():
            return {
                "ok": False,
                "channel": platform_name,
                "platform": platform_name,
                "results": [],
                "error": "Missing body",
                "created_at": datetime.now(timezone.utc).isoformat(),
            }

        try:
            platform = Platform(platform_name.lower())
        except ValueError:
            return {
                "ok": False,
                "channel": platform_name,
                "platform": platform_name,
                "results": [],
                "error": f"Unknown platform {platform_name}",
                "created_at": datetime.now(timezone.utc).isoformat(),
            }

        platform_recipients = normalized_recipients.get(platform.value, [])

        if not platform_recipients and platform != Platform.TELEGRAM:
            return {
                "ok": False,
                "channel": platform_name,
                "platform": platform_name,
                "results": [],
                "error": f"No recipients for {platform_name}",
                "created_at": datetime.now(timezone.utc).isoformat(),
            }

        try:
            log_event(
                event_type="send_attempt",
                status="pending",
                metadata={
                    "channel": platform_name,
                    "recipient_count": len(platform_recipients),
                },
                correlation_id=correlation_id,
                actor=actor,
                admin_id=admin_id,
            )

            if platform == Platform.EMAIL:
                email_body = body

                if translations:
                    email_body += "\n\n" + "=" * 40 + "\n"
                    email_body += "Translated Versions\n"
                    email_body += "=" * 40 + "\n"

                    for lang, content in translations.items():
                        translated_subject = content.get("subject", "")
                        translated_body = content.get("body", "")

                        email_body += f"\n[{lang.upper()}]\n"

                        if translated_subject:
                            email_body += f"Subject: {translated_subject}\n"

                        email_body += f"{translated_body}\n"

                result = send_email_message(
                    to_emails=platform_recipients,
                    subject=subject,
                    body=email_body,
                )

            elif platform == Platform.TELEGRAM:
                result = send_telegram_message(
                    recipients=platform_recipients,
                    subject=subject,
                    body=body,
                    translations=translations,
                )

            elif platform == Platform.SMS:
                result = send_sms_message(
                    recipients=platform_recipients,
                    subject=subject,
                    body=body,
                    translations=translations
                )

            log_event(
                event_type="send_status",
                status="success" if result.get("ok") else "failed",
                metadata={
                    "channel": platform_name,
                    "results": result.get("results", []),
                },
                correlation_id=correlation_id,
                actor=actor,
                admin_id=admin_id,
            )

            return {
                **result,
                "platform": platform_name,
                "created_at": datetime.now(timezone.utc).isoformat(),
            }

        except Exception as e:
            logger.exception(
                "DistributorAgent: Error sending via %s",
                platform_name,
            )

            error_result = {
                "ok": False,
                "channel": platform_name,
                "platform": platform_name,
                "results": [],
                "error": str(e),
                "created_at": datetime.now(timezone.utc).isoformat(),
            }

            log_event(
                event_type="send_status",
                status="failed",
                metadata={
                    "channel": platform_name,
                    "results": [],
                    "error": str(e),
                },
                correlation_id=correlation_id,
                actor=actor,
                admin_id=admin_id,
            )

            return error_result


_distributor_instance: Optional[DistributorAgent] = None


def get_distributor_agent() -> DistributorAgent:
    global _distributor_instance

    if _distributor_instance is None:
        _distributor_instance = DistributorAgent()

    return _distributor_instance