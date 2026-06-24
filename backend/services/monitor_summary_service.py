from collections import defaultdict
from datetime import datetime
from statistics import mean
from typing import Any, Dict, List

from backend.services.metrics_service import compute_metrics, compute_advanced_metrics

SUCCESS_STATUSES = {"sent", "delivered", "success"}
PENDING_STATUSES = {"pending", "queued", "sending"}
FAILURE_STATUSES = {"failed", "error"}
PARTIAL_STATUSES = {"partial", "partial_success", "partial_failure"}

def _classify_send_log(log: Dict[str, Any]) -> str:
    """Normalize send_status audit logs into monitor status buckets."""
    metadata = log.get("metadata", {}) or {}
    results = metadata.get("results", []) or []

    if results:
        statuses = {
            str(row.get("status", "")).lower().strip()
            for row in results
            if isinstance(row, dict)
        }

        has_success = bool(statuses & SUCCESS_STATUSES)
        has_failure = bool(statuses & FAILURE_STATUSES)
        has_pending = bool(statuses & PENDING_STATUSES)

        if has_success and not has_failure and not has_pending:
            return "success"

        if has_success and (has_failure or has_pending):
            return "partial"

        if has_failure and not has_success:
            return "failed"

        if has_pending and not has_success and not has_failure:
            return "pending"

    status = str(log.get("status") or "").lower().strip()

    if status in SUCCESS_STATUSES:
        return "success"

    if status in FAILURE_STATUSES:
        return "failed"

    if status in PARTIAL_STATUSES:
        return "partial"

    if status in PENDING_STATUSES:
        return "pending"

    return "unknown"

def build_monitor_summary(logs: List[Dict[str, Any]]) -> Dict[str, Any]:
    grouped = defaultdict(list)

    for log in logs:
        correlation_id = log.get("correlation_id") or "unknown"
        grouped[correlation_id].append(log)

    total_incidents = len(grouped)

    send_statuses = [
        log for log in logs
        if log.get("event_type") == "send_status"
    ]

    classified_send_statuses = [
        _classify_send_log(log)
        for log in send_statuses
    ]

    successful_sends = [
        status for status in classified_send_statuses
        if status == "success"
    ]

    failed_sends = [
        status for status in classified_send_statuses
        if status == "failed"
    ]

    partial_sends = [
        status for status in classified_send_statuses
        if status == "partial"
    ]

    partial_failure_rate = (
        round((len(partial_sends) / len(send_statuses)) * 100, 1)
        if send_statuses
        else 0.0
    )

    success_rate = (
        round((len(successful_sends) / len(send_statuses)) * 100, 1)
        if send_statuses
        else 0.0
    )

    failure_rate = (
        round((len(failed_sends) / len(send_statuses)) * 100, 1)
        if send_statuses
        else 0.0
    )

    channel_stats = defaultdict(
        lambda: {
            "attempts": 0,
            "success": 0,
            "failed": 0,
            "partial_success": 0,
        }
    )

    for log in send_statuses:
        metadata = log.get("metadata", {}) or {}
        channel = metadata.get("channel", "unknown")
        status = _classify_send_log(log)

        channel_stats[channel]["attempts"] += 1

        if status == "partial":
            channel_stats[channel]["partial_success"] += 1
        elif status in channel_stats[channel]:
            channel_stats[channel][status] += 1

    channel_rows = []

    for channel, stats in channel_stats.items():
        attempts = stats["attempts"]
        success = stats["success"]

        channel_rows.append(
            {
                "channel": channel,
                "attempts": attempts,
                "success": success,
                "failed": stats["failed"],
                "partial_success": stats["partial_success"],
                "success_rate_%": round((success / attempts) * 100, 1)
                if attempts
                else 0.0,
            }
        )

    incident_rows = []
    metrics_cache = {}

    for correlation_id, incident_logs in grouped.items():
        incident_logs = sorted(
            incident_logs,
            key=lambda item: item.get("created_at") or "",
        )

        metrics = compute_metrics(incident_logs)
        metrics_cache[correlation_id] = metrics

        latest_translation = None
        draft_log = None
        send_logs = []

        for log in incident_logs:
            if log.get("event_type") == "draft_generated":
                draft_log = log
            elif log.get("event_type") == "translation_completed":
                latest_translation = log
            elif log.get("event_type") == "send_status":
                send_logs.append(log)

        severity = ""

        if draft_log:
            metadata = draft_log.get("metadata", {}) or {}
            severity = metadata.get("severity", "")

        base_id = (
            correlation_id[:8]
            if correlation_id != "unknown"
            else "unknown"
        )

        if send_logs:
            for index, send_log in enumerate(send_logs):
                send_metadata = send_log.get("metadata", {}) or {}
                send_channel = send_metadata.get("channel", "")
                send_status = _classify_send_log(send_log)
                recipient_count = len(send_metadata.get("results", []) or [])
                send_time = send_log.get("created_at")

                incident_rows.append(
                    {
                        "row_id": f"{correlation_id}:{send_channel}:{index}:{send_time}",
                        "time": send_time,
                        "id": (
                            f"{base_id}-{index + 1}"
                            if len(send_logs) > 1
                            else base_id
                        ),
                        "correlation_id": correlation_id,
                        "severity": severity,
                        "status": send_status,
                        "channel": send_channel,
                        "recipients": recipient_count,
                        "draft_latency": metrics.get("draft_latency"),
                        "translation_latency": metrics.get("translation_latency"),
                        "ai_latency": metrics.get("ai_latency"),
                        "dispatch_latency": metrics.get("dispatch_latency"),
                        "final_delivery_latency": metrics.get("final_delivery_latency"),
                        "end_to_end_latency": metrics.get("end_to_end_latency"),
                        "retries": metrics.get("retry_count"),
                        "fallback": bool(metrics.get("fallback_used")),
                        "state": "completed",
                        "is_complete": True,
                    }
                )
        else:
            if latest_translation:
                incident_time = latest_translation.get("created_at")
            elif draft_log:
                incident_time = draft_log.get("created_at")
            else:
                incident_time = (
                    incident_logs[-1].get("created_at")
                    if incident_logs
                    else None
                )

            incident_rows.append(
                {
                    "row_id": f"{correlation_id}:pending",
                    "time": incident_time,
                    "id": base_id,
                    "correlation_id": correlation_id,
                    "severity": severity,
                    "status": "",
                    "channel": "",
                    "recipients": 0,
                    "draft_latency": metrics.get("draft_latency"),
                    "translation_latency": metrics.get("translation_latency"),
                    "ai_latency": metrics.get("ai_latency"),
                    "dispatch_latency": metrics.get("dispatch_latency"),
                    "final_delivery_latency": metrics.get("final_delivery_latency"),
                    "end_to_end_latency": metrics.get("end_to_end_latency"),
                    "retries": metrics.get("retry_count"),
                    "fallback": bool(metrics.get("fallback_used")),
                    "state": "in_progress",
                    "is_complete": False,
                }
            )

    draft_latencies = []
    translation_latencies = []
    dispatch_latencies = []
    final_delivery_latencies = []
    ai_latencies = []

    for metrics in metrics_cache.values():
        if metrics.get("draft_latency") is not None:
            draft_latencies.append(metrics["draft_latency"])

        if metrics.get("translation_latency") is not None:
            translation_latencies.append(metrics["translation_latency"])

        if metrics.get("dispatch_latency") is not None:
            dispatch_latencies.append(metrics["dispatch_latency"])

        if metrics.get("final_delivery_latency") is not None:
            final_delivery_latencies.append(metrics["final_delivery_latency"])

        if metrics.get("ai_latency") is not None:
            ai_latencies.append(metrics["ai_latency"])

    avg_draft_latency = round(mean(draft_latencies), 2) if draft_latencies else None
    avg_translation_latency = round(mean(translation_latencies), 2) if translation_latencies else None
    avg_dispatch_latency = round(mean(dispatch_latencies), 2) if dispatch_latencies else None
    avg_final_delivery_latency = (
        round(mean(final_delivery_latencies), 2)
        if final_delivery_latencies else None
    )
    avg_latency = round(mean(ai_latencies), 2) if ai_latencies else None

    total_recipients = sum(
        m.get("total_recipients", 0)
        for m in metrics_cache.values()
    )

    delivered_recipients = sum(
        m.get("delivered_recipients", 0)
        for m in metrics_cache.values()
    )

    delivery_coverage = (
        round((delivered_recipients / total_recipients) * 100, 1)
        if total_recipients
        else 0.0
    )

    avg_latency = round(mean(ai_latencies), 2) if ai_latencies else None

    completed_metrics = [
        metrics
        for correlation_id, metrics in metrics_cache.items()
        if any(
            log.get("event_type") == "send_status"
            for log in grouped.get(correlation_id, [])
        )
    ]

    retry_counts = [
        metrics["retry_count"]
        for metrics in completed_metrics
        if metrics.get("retry_count") is not None
    ]

    fallback_count = sum(
        1 for metrics in completed_metrics
        if metrics.get("fallback_used")
    )

    avg_retry = round(mean(retry_counts), 2) if retry_counts else 0
    fallback_rate = (
        round((fallback_count / len(completed_metrics)) * 100, 1)
        if completed_metrics
        else 0.0
    )

    platform_latency = defaultdict(list)
    send_attempt_map = defaultdict(list)

    for log in logs:
        if log.get("event_type") == "send_attempt":
            correlation_id = log.get("correlation_id")
            if correlation_id:
                send_attempt_map[correlation_id].append(log)

    for log in send_statuses:
        metadata = log.get("metadata", {}) or {}
        channel = metadata.get("channel", "unknown")
        created_at = log.get("created_at")
        correlation_id = log.get("correlation_id")

        if not created_at or not correlation_id:
            continue

        try:
            send_time = datetime.fromisoformat(created_at)
        except Exception:
            continue

        previous_attempt = None

        for attempt in reversed(send_attempt_map.get(correlation_id, [])):
            attempt_metadata = attempt.get("metadata", {}) or {}
            if attempt_metadata.get("channel") == channel:
                previous_attempt = attempt
                break

        if not previous_attempt:
            continue

        try:
            attempt_time = datetime.fromisoformat(previous_attempt.get("created_at"))
        except Exception:
            continue

        latency = (send_time - attempt_time).total_seconds()

        if latency >= 0:
            platform_latency[channel].append(latency)

    platform_health_rows = []

    for row in channel_rows:
        channel = row["channel"]
        latencies = platform_latency.get(channel, [])

        platform_health_rows.append(
            {
                "channel": channel,
                "success_rate_%": row["success_rate_%"],
                "attempts": row["attempts"],
                "avg_latency_s": round(mean(latencies), 2) if latencies else None,
            }
        )

    incident_rows.sort(
        key=lambda row: row.get("time") or "",
        reverse=True,
    )

    return {
        "summary": {
            "total_incidents": total_incidents,
            "partial_failure_rate": partial_failure_rate,
            "delivery_coverage": delivery_coverage,
            "successful_sends": len(successful_sends),
            "failed_sends": len(failed_sends),
            "partial_sends": len(partial_sends),
            "success_rate": success_rate,
            "failure_rate": failure_rate,
            "avg_draft_latency": avg_draft_latency,
            "avg_translation_latency": avg_translation_latency,
            "avg_dispatch_latency": avg_dispatch_latency,
            "avg_final_delivery_latency": avg_final_delivery_latency,
            "avg_latency": avg_latency,
            "avg_retry": avg_retry,
            "fallback_rate": fallback_rate,
        },
        "advanced": compute_advanced_metrics(logs) if logs else {
            "p50_latency": None,
            "p95_latency": None,
            "stuck_incidents": 0,
            "stuck_rate": 0,
            "sla_rate": 0,
        },
        "channel_rows": channel_rows,
        "incident_rows": incident_rows,
        "platform_health_rows": platform_health_rows,
    }