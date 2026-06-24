from typing import List

from backend.logger import get_logger
from backend.config import SENDGRID_API_KEY, FROM_EMAIL, EMAIL_NAME, MOCK_EMAIL_DELIVERY

logger = get_logger(__name__)

try:
    from sendgrid import SendGridAPIClient
    from sendgrid.helpers.mail import Mail, From
except Exception as e:
    SendGridAPIClient = None
    Mail = None
    logger.debug("SendGrid import failed: %s", e)


def send_email_message(to_emails: List[str], subject: str, body: str) -> dict:
    # Load configuration from environment/global variables
    api_key = SENDGRID_API_KEY
    from_email = FROM_EMAIL
    email_name = EMAIL_NAME

    if MOCK_EMAIL_DELIVERY:
        logger.info(
            "Mock email delivery enabled; not calling SendGrid for %s recipient(s)",
            len(to_emails),
        )

        delivery_results = [
            {
                "recipient": email,
                "status": "sent",
                "provider": "sendgrid-mock",
                "mock": True,
            }
            for email in to_emails
        ]

        return {
            "ok": True,
            "channel": "email",
            "results": delivery_results,
            "success_count": len(delivery_results),
            "failure_count": 0,
            "partial": False,
            "mock": True,
            "error": None,
        }
    
    # Preflight Check: Ensure all necessary credentials and libraries are available
    if not api_key or not from_email or SendGridAPIClient is None:
        msg = "SENDGRID_API_KEY or FROM_EMAIL not configured or sendgrid package missing"
        logger.warning("send_email preflight failure: %s", msg)
        delivery_results = []

        for email in to_emails:
            delivery_results.append({
                "recipient": email,
                "status": "failed",
                "error": msg,
                "provider": "sendgrid"
            })

        return {
            "ok": False,
            "channel": "email",
            "results": delivery_results,
            "error": msg
        }

    # Initialize the SendGrid client and construct the Mail object
    client = SendGridAPIClient(api_key)
    message = Mail(
        from_email=From(from_email, email_name), 
        to_emails=to_emails, 
        subject=subject, 
        plain_text_content=body
    )
    
    try:
        # Attempt to transmit the email via SendGrid's infrastructure
        resp = client.send(message)

        status = getattr(resp, "status_code", None)
        logger.info("Email sent to %s status=%s", to_emails, status)

        is_success = bool(status and status < 300)

        delivery_results = []

        for email in to_emails:
            delivery_results.append({
                "recipient": email,
                "status": "sent" if is_success else "failed",
                "provider": "sendgrid"
            })

        success_count = sum(1 for r in delivery_results if r["status"] == "sent")
        failure_count = len(delivery_results) - success_count

        ok = success_count > 0

        return {
            "ok": ok,
            "channel": "email",
            "results": delivery_results,
            "success_count": success_count,
            "failure_count": failure_count,
            "partial": success_count > 0 and failure_count > 0,
            "error": None if ok else f"SendGrid returned non-success status: {status}"
        }
        
    except Exception as e:
        # Log the full stack trace and return the error message for debugging
        logger.exception("SendGrid send error")
        error_msg = str(e)
        # Try to extract more details from SendGrid response
        if hasattr(e, 'response') and e.response is not None:
            try:
                error_body = e.response.body
                error_msg += f" | Response: {error_body}"
            except:
                pass
        delivery_results = []

        for email in to_emails:
            delivery_results.append({
                "recipient": email,
                "status": "failed",
                "error": error_msg,
                "provider": "sendgrid"
            })

        return {
            "ok": False,
            "channel": "email",
            "results": delivery_results,
            "error": error_msg
        }


def send_password_reset_email(to_email: str, reset_url: str, expires_minutes: int) -> dict:
    subject = "Reset your Flare password"
    body = (
        "We received a request to reset your Flare password.\n\n"
        f"Open this link within {expires_minutes} minutes to set a new password:\n"
        f"{reset_url}\n\n"
        "If you did not request this, you can ignore this email. "
        "Your password will not change until a new one is submitted."
    )

    return send_email_message([to_email], subject, body)
