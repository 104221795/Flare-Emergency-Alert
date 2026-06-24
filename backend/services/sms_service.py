import requests
from typing import List, Dict, Any, Optional
import uuid

from backend.logger import get_logger
from backend.config import MACRODROID_WEBHOOK_URL, public_backend_url, MOCK_SMS_DELIVERY

logger = get_logger(__name__)


def _format_translation_section(lang: str, content: Dict) -> Optional[str]:
    if not isinstance(content, dict):
        return None

    translated_subject = str(content.get("subject") or "").strip()
    translated_body = str(content.get("body") or "").strip()

    if not translated_subject and not translated_body:
        return None

    translated_parts = [f"--- {str(lang).upper()} ---"]

    if translated_subject:
        translated_parts.append(translated_subject)

    if translated_body:
        translated_parts.append(translated_body)

    return "\n".join(translated_parts)


def _format_sms_message(
    subject: str,
    body: str,
    translations: Dict = None,
) -> str:
    parts = []

    if subject and subject.strip():
        parts.append(subject.strip())

    if body and body.strip():
        parts.append(body.strip())

    if isinstance(translations, dict):
        for lang, content in translations.items():
            section = _format_translation_section(lang, content)

            if section:
                parts.append(section)

    return "\n\n".join(parts)

def send_sms_message(
    recipients: List[str],
    subject: str,
    body: str,
    translations: Dict = None,
) -> Dict[str, Any]:
    webhook_url = MACRODROID_WEBHOOK_URL

    # Filter out empty recipients
    actual_recipients = [r for r in recipients if r]

    if not actual_recipients:
        return {
            "ok": False,
            "channel": "sms",
            "results": [
                {
                    "recipient": None,
                    "status": "failed",
                    "error": "No valid SMS recipients"
                }
            ],
            "success_count": 0,
            "failure_count": 1,
            "partial": False,
            "error": "No valid SMS recipients"
        }

    if MOCK_SMS_DELIVERY:
        logger.info(
            "Mock SMS delivery enabled; not calling MacroDroid for %s recipient(s)",
            len(actual_recipients),
        )

        delivery_results = [
            {
                "recipient": phone_number,
                "status": "delivered",
                "message_id": str(uuid.uuid4()),
                "provider": "macrodroid-mock",
                "mock": True,
            }
            for phone_number in actual_recipients
        ]

        return {
            "ok": True,
            "channel": "sms",
            "results": delivery_results,
            "success_count": len(delivery_results),
            "failure_count": 0,
            "partial": False,
            "mock": True,
            "error": None,
        }

    if not webhook_url:
        error_msg = "MACRODROID_WEBHOOK_URL not configured"
        return {
            "ok": False,
            "channel": "sms",
            "results": [
                {"recipient": r, "status": "failed", "error": error_msg}
                for r in actual_recipients
            ],
            "error": error_msg,
            "success_count": 0,
            "failure_count": len(actual_recipients),
            "partial": False
        }

    MAX_SMS_LOG_THRESHOLD = 160

    full_text = _format_sms_message(
        subject=subject,
        body=body,
        translations=translations,
    )

    if len(full_text) > MAX_SMS_LOG_THRESHOLD:
        logger.warning(
            f"SMS length {len(full_text)} exceeds {MAX_SMS_LOG_THRESHOLD} chars "
            f"(may be split into multiple messages)"
        )

    sms_body = full_text
    
    results = []
    
    for phone_number in actual_recipients:
        message_id = str(uuid.uuid4())
        try:
            # Call Macrodroid webhook with phone number and message
            callback_base_url = (public_backend_url or "").rstrip("/")

            params = {
                "phone_number": phone_number,
                "sms_message": sms_body,
                "message_id": message_id,
                "BASE_URL": callback_base_url,
                "base_url": callback_base_url,
            }
            
            response = requests.get(
                webhook_url,
                params=params,
                timeout=10
            )
            
            # Check if request was successful
            if response.status_code == 200:
                results.append({
                    "recipient": phone_number,
                    "status": "pending",
                    "message_id": message_id,
                })
                logger.info(f"SMS sent to {phone_number}, status={response.status_code}")
            else:
                results.append({
                    "recipient": phone_number,
                    "status": "failed",
                    "error": f"Macrodroid returned status {response.status_code}: {response.text}"
                })
                logger.warning(f"SMS send failed for {phone_number}, status={response.status_code}")
        
        except requests.exceptions.Timeout:
            results.append({
                "recipient": phone_number,
                "status": "failed",
                "error": "Request timeout"
            })
            logger.error(f"SMS request timeout for {phone_number}")
        
        except requests.exceptions.ConnectionError as e:
            results.append({
                "recipient": phone_number,
                "status": "failed",
                "error": f"Connection error: {str(e)}"
            })
            logger.error(f"SMS connection error for {phone_number}: {e}")
        
        except Exception as e:
            results.append({
                "recipient": phone_number,
                "status": "failed",
                "error": str(e)
            })
            logger.exception(f"Unexpected error sending SMS to {phone_number}")
    
    # Calculate success/failure counts
    success_count = sum(1 for r in results if r["status"] == "pending")
    failure_count = len(results) - success_count

    has_failed = any(r["status"] == "failed" for r in results)
    has_pending = any(r["status"] == "pending" for r in results)

    error = None

    if has_failed and not has_pending:
        error = "All SMS messages failed"
    
    ok = success_count > 0
    
    return {
        "ok": ok,
        "channel": "sms",
        "results": results,
        "success_count": success_count,
        "failure_count": len([r for r in results if r["status"] == "failed"]),
        "partial": has_failed and has_pending,
        "error": error
    }
