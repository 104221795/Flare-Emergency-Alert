from typing import Dict, Any

from backend.services.metrics_service import compute_metrics
from backend.services.metrics_service import compute_advanced_metrics

from backend.logger import get_logger

logger = get_logger(__name__)


def _latest_log(logs, event_type: str):
    filtered = [l for l in logs if l.get("event_type") == event_type]
    return filtered[-1] if filtered else None


def run_monitor_agent(logs, current_delivery=None, planned_platforms=None):
    issues = []
    actions = []

    # =========================
    # DRAFTER CHECK
    # =========================
    latest_draft = _latest_log(logs, "draft_generated")
    if latest_draft:
        draft_status = latest_draft.get("status")
        draft_meta = latest_draft.get("metadata", {}) or {}

        if draft_status == "failed":
            issues.append({
                "type": "draft_failure",
                "severity": "high",
                "details": "Draft generation failed and fallback content was used.",
            })
            actions.append({
                "action": "retry_draft",
                "target": "drafter",
                "data": {}
            })

        elif draft_status == "fallback":
            issues.append({
                "type": "draft_fallback_used",
                "severity": "medium",
                "details": "Draft generation used fallback content and should be reviewed.",
            })
            actions.append({
                "action": "review_draft",
                "target": "hitl",
                "data": {}
            })

    # =========================
    # TRANSLATION CHECK
    # =========================
    latest_translation = _latest_log(logs, "translation_completed")
    if latest_translation:
        tr_status = latest_translation.get("status")
        tr_meta = latest_translation.get("metadata", {}) or {}

        confidence = tr_meta.get("confidence")
        failed_languages = tr_meta.get("failed_languages", []) or []
        numeric_mismatches = tr_meta.get("numeric_mismatches", {}) or {}
        flagged = tr_meta.get("flagged", False)

        mismatch_langs = [lang for lang, bad in numeric_mismatches.items() if bad]

        if tr_status == "failed":
            issues.append({
                "type": "translation_failure",
                "severity": "high",
                "details": "Translation failed for one or more languages.",
                "failed_languages": failed_languages,
            })
            actions.append({
                "action": "retry_translation",
                "target": "translator",
                "data": {
                    "failed_languages": failed_languages
                }
            })

        elif tr_status == "partial_success" or flagged or mismatch_langs:
            issues.append({
                "type": "translation_review_required",
                "severity": "medium",
                "details": "Translation quality requires review.",
                "confidence": confidence,
                "failed_languages": failed_languages,
                "numeric_mismatch_languages": mismatch_langs,
            })
            actions.append({
                "action": "review_translation",
                "target": "hitl",
                "data": {
                    "failed_languages": failed_languages,
                    "numeric_mismatch_languages": mismatch_langs,
                }
            })

            if confidence is not None and confidence < 0.85:
                actions.append({
                    "action": "retry_translation",
                    "target": "translator",
                    "data": {}
                })

    # =========================
    # DELIVERY CHECK
    # =========================
    if current_delivery:
        delivery_results = current_delivery.get("results", {}) or {}

        for channel, result in delivery_results.items():
            ok = result.get("ok", False)
            rows = result.get("results", []) or []

            failed = [r for r in rows if r.get("status") == "failed"]

            if not ok or failed:
                failed_recipients = [
                    r.get("recipient")
                    for r in failed
                    if r.get("recipient")
                ]

                issues.append({
                    "type": "delivery_failure",
                    "channel": channel,
                    "failed_recipients": failed_recipients,
                })

                actions.append({
                    "action": "retry_send",
                    "target": channel,
                    "data": {"recipients": failed_recipients},
                })

                # Only suggest automatic fallback when the original planned
                # platforms indicate a single primary choice. If the operator
                # explicitly selected multiple planned platforms, we avoid
                # automatically escalating to other channels.
                try:
                    multi_planned = isinstance(planned_platforms, (list, tuple)) and len(planned_platforms) > 1
                except Exception:
                    multi_planned = False

                if not multi_planned:
                    actions.append({
                        "action": "fallback_send",
                        "target": channel,
                        "data": {"recipients": failed_recipients},
                    })

    # =========================
    # MISSING STEP CHECK
    # =========================
    has_draft = any(l.get("event_type") == "draft_generated" for l in logs)
    has_send = any(l.get("event_type") == "send_status" for l in logs)

    if has_draft and not has_send:
        issues.append({
            "type": "missing_send_step",
            "severity": "medium",
            "details": "Draft/translation completed, but dispatch has not happened yet.",
        })
        actions.append({
            "action": "await_human_approval",
            "target": "hitl",
            "data": {}
        })

    metrics = compute_metrics(logs)
    advanced = compute_advanced_metrics(logs)

    # === ESCALATION RULES ===
    if metrics.get("retry_count", 0) > 3:
        issues.append({
            "type": "excessive_retries",
            "severity": "high",
            "details": "Too many retries detected."
        })

    if metrics.get("ai_latency") and metrics["ai_latency"] > 60:
        issues.append({
            "type": "high_latency",
            "severity": "high",
            "details": "Incident latency exceeded 60 seconds."
        })

    result = {
        "issues": issues,
        "actions": actions,
        "metrics": {
            **metrics,
            **advanced
        }
    }

    logger.info("Monitor agent result: %s", result)
    return result