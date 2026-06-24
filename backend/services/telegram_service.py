import requests
import re
from typing import List, Dict, Any

from backend.logger import get_logger
from backend.config import TELEGRAM_BOT_TOKEN, TELEGRAM_CHAT_ID

logger = get_logger(__name__)


def _escape_markdown(text: str) -> str:
    if not text:
        return ""
    return re.sub(r'([_*\[\]()~`>#+\-=|{}.!])', r'\\\1', text)


def _format_message(subject: str, body: str) -> str:
    subject_escaped = _escape_markdown(subject)
    body_escaped = _escape_markdown(body)
    return f"*{subject_escaped}*\n\n{body_escaped}"


def send_telegram_message(
    recipients: List[str],
    subject: str,
    body: str,
    translations: Dict = None,
) -> Dict[str, Any]:

    bot_token = TELEGRAM_BOT_TOKEN
    chat_id_default = TELEGRAM_CHAT_ID

    if not bot_token:
        error_msg = "TELEGRAM_BOT_TOKEN not configured"
        return {
            "ok": False,
            "channel": "telegram",
            "results": [
                {"recipient": r, "status": "failed", "error": error_msg}
                for r in recipients
            ],
            "error": error_msg
        }

    api_url = f"https://api.telegram.org/bot{bot_token}"
    full_body = body

    if translations:
        for lang, item in translations.items():
            translated = item.get("body", "").strip()

            if translated:
                full_body += f"\n\n--- {lang.upper()} ---\n{translated}"

    message = _format_message(subject, full_body)

    actual_recipients = [r for r in recipients if r]

    if not actual_recipients:
        actual_recipients = [chat_id_default] if chat_id_default else []

    results = []

    if not actual_recipients:
        return {
            "ok": False,
            "channel": "telegram",
            "results": [
                {
                    "recipient": None,
                    "status": "failed",
                    "error": "No valid telegram recipients"
                }
            ],
            "success_count": 0,
            "failure_count": 1,
            "partial": False,
            "error": "No valid telegram recipients"
        }

    for chat_id in actual_recipients:
        try:
            resp = requests.post(
                f"{api_url}/sendMessage",
                json={
                    "chat_id": chat_id,
                    "text": message,
                    "parse_mode": "MarkdownV2"
                },
                timeout=10
            )

            if resp.status_code == 200:
                results.append({
                    "recipient": chat_id,
                    "status": "sent",
                })
            else:
                results.append({
                    "recipient": chat_id,
                    "status": "failed",
                    "error": resp.text
                })

        except Exception as e:
            results.append({
                "recipient": chat_id,
                "status": "failed",
                "error": str(e)
            })

    success_count = sum(1 for r in results if r["status"] == "sent")
    failure_count = len(results) - success_count

    ok = success_count > 0

    return {
        "ok": ok,
        "channel": "telegram",
        "results": results,
        "success_count": success_count,
        "failure_count": failure_count,
        "partial": success_count > 0 and failure_count > 0,
        "error": None if ok else "All telegram messages failed"
    }