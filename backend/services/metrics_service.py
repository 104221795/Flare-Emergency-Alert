from typing import Dict, Any, List
from datetime import datetime, timezone
import numpy as np
from collections import defaultdict

from backend.config import SLA_THRESHOLD


def _parse_time(ts):
    if not ts:
        return None

    if isinstance(ts, datetime):
        parsed = ts
    else:
        parsed = datetime.fromisoformat(str(ts).replace("Z", "+00:00"))

    if parsed.tzinfo is None:
        return parsed.replace(tzinfo=timezone.utc)

    return parsed.astimezone(timezone.utc)


def _find_event(logs, event_type):
    return [l for l in logs if l["event_type"] == event_type]


def compute_metrics(logs: List[Dict[str, Any]]) -> Dict[str, Any]:
    """
    Compute latency + reliability metrics from audit logs
    """

    metrics = {}

    # Extract timestamps
    draft_logs = _find_event(logs, "draft_generated")
    translation_logs = _find_event(logs, "translation_completed")
    send_logs = _find_event(logs, "send_status")

    draft_start_logs = _find_event(logs, "draft_started")
    translation_start_logs = _find_event(logs, "translation_started")
    send_attempt_logs = _find_event(logs, "send_attempt")

    start_time = _parse_time(logs[0]["created_at"]) if logs else None
    end_time = _parse_time(logs[-1]["created_at"]) if logs else None

    # Draft latency (AI)
    if draft_start_logs and draft_logs:
        draft_start = _parse_time(draft_start_logs[0]["created_at"])
        draft_end = _parse_time(draft_logs[-1]["created_at"])

        if draft_start and draft_end:
            metrics["draft_latency"] = (draft_end - draft_start).total_seconds()

    # Translation latency (AI)
    if translation_logs:
        if translation_start_logs:
            translation_start = _parse_time(translation_start_logs[0]["created_at"])
        else:
            # fallback for old logs
            translation_start = _parse_time(draft_logs[-1]["created_at"]) if draft_logs else None

        translation_end = _parse_time(translation_logs[-1]["created_at"])

        if translation_start and translation_end:
            metrics["translation_latency"] = (
                translation_end - translation_start
            ).total_seconds()

    # Dispatch latency
    if send_attempt_logs and send_logs:
        dispatch_start_log = send_attempt_logs[0]
        dispatch_start = _parse_time(dispatch_start_log["created_at"])

        primary_channel = (
            dispatch_start_log.get("metadata") or {}
        ).get("channel")

        dispatch_end = None

        # find last send_status for primary channel sequence (NOT fallback)
        for log in reversed(send_logs):
            metadata = log.get("metadata") or {}
            if metadata.get("channel") == primary_channel:
                dispatch_end = _parse_time(log["created_at"])
                break

        # fallback (if no matching success found)
        if dispatch_end is None:
            dispatch_end = _parse_time(send_logs[-1]["created_at"])

        if dispatch_start and dispatch_end:
            metrics["dispatch_latency"] = (
                dispatch_end - dispatch_start
            ).total_seconds()

    # Final delivery latency (includes fallback)
    if send_attempt_logs and send_logs:
        final_start = _parse_time(send_attempt_logs[0]["created_at"])

        final_success_logs = [
            log for log in send_logs
            if log.get("status") == "success"
        ]

        if final_success_logs:
            final_end = _parse_time(final_success_logs[-1]["created_at"])

            if final_start and final_end:
                metrics["final_delivery_latency"] = (
                    final_end - final_start
                ).total_seconds()

    # End-to-end latency
    if start_time and end_time:
        metrics["end_to_end_latency"] = (end_time - start_time).total_seconds()

    # AI latency (draft + translation only)
    ai_parts = []

    if metrics.get("draft_latency") is not None:
        ai_parts.append(metrics["draft_latency"])

    if metrics.get("translation_latency") is not None:
        ai_parts.append(metrics["translation_latency"])

    if ai_parts:
        metrics["ai_latency"] = round(sum(ai_parts), 2)

    # Reliability metrics
    attempts_per_channel = defaultdict(int)

    for log in logs:
        if log["event_type"] == "send_attempt":
            channel = log.get("metadata", {}).get("channel")
            if channel:
                attempts_per_channel[channel] += 1

    retry_count = 0

    for ch, count in attempts_per_channel.items():
        if count > 1:
            retry_count += (count - 1)

    metrics["retry_count"] = retry_count

    fallback_used = any(
        (log.get("metadata") or {}).get("fallback_from")
        for log in send_logs
    )

    metrics["fallback_used"] = fallback_used

    # Delivery success rate
    latest_results = {}

    for log in send_logs:
        results = log.get("metadata", {}).get("results", [])
        for r in results:
            recipient = r.get("recipient") or f"unknown_{id(r)}"
            latest_results[recipient] = r

    all_results = list(latest_results.values())

    success_states = {"sent", "delivered", "success"}
    failure_states = {"failed", "error"}

    success_count = sum(
        1
        for r in all_results
        if str(r.get("status", "")).lower() in success_states
    )

    failure_count = sum(
        1
        for r in all_results
        if str(r.get("status", "")).lower() in failure_states
    )

    if success_count > 0 and failure_count == 0:
        final_status = "success"
    elif success_count > 0 and failure_count > 0:
        final_status = "partial"
    elif success_count == 0 and failure_count > 0:
        final_status = "failed"
    else:
        final_status = "unknown"

    metrics["final_status"] = final_status
    metrics["is_partial_failure"] = final_status == "partial"
    metrics["success_count"] = success_count
    metrics["failure_count"] = failure_count

    # Delivery coverage (recipient-level)
    total_recipients = len(all_results)
    delivered_recipients = sum(
        1
        for r in all_results
        if str(r.get("status", "")).lower() in success_states
    )

    metrics["total_recipients"] = total_recipients
    metrics["delivered_recipients"] = delivered_recipients

    if total_recipients > 0:
        metrics["delivery_coverage"] = round(
            (delivered_recipients / total_recipients) * 100, 1
        )
    else:
        metrics["delivery_coverage"] = 0.0

    return metrics

def compute_advanced_metrics(all_logs: List[Dict[str, Any]]) -> Dict[str, Any]:
    """
    Compute system-wide advanced metrics.

    SLA Rate means:
    percentage of successful or partially successful workflows whose
    end-to-end latency is within SLA_THRESHOLD.
    Failed dispatches do not count as SLA successes.
    """

    from collections import defaultdict

    grouped = defaultdict(list)

    for log in all_logs:
        cid = log.get("correlation_id") or "unknown"
        grouped[cid].append(log)

    delivered_latencies = []
    stuck_count = 0

    now = datetime.now(timezone.utc)

    for cid, logs in grouped.items():
        logs = sorted(logs, key=lambda x: x.get("created_at") or "")

        metrics = compute_metrics(logs)

        has_send = any(
            log.get("event_type") == "send_status"
            for log in logs
        )

        final_status = metrics.get("final_status")

        if has_send and final_status in {"success", "partial"}:
            latency = metrics.get("end_to_end_latency")

            if latency is not None:
                delivered_latencies.append(latency)

        last_time = _parse_time(logs[-1].get("created_at")) if logs else None

        if not has_send and last_time:
            if (now - last_time).total_seconds() > 60:
                stuck_count += 1

    if delivered_latencies:
        p50 = round(np.percentile(delivered_latencies, 50), 2)
        p95 = round(np.percentile(delivered_latencies, 95), 2)
    else:
        p50 = None
        p95 = None

    total = len(grouped)
    stuck_rate = round((stuck_count / total) * 100, 1) if total else 0

    if not delivered_latencies:
        sla_rate = 0
    else:
        within_sla = [
            latency
            for latency in delivered_latencies
            if latency <= SLA_THRESHOLD
        ]

        sla_rate = round(
            (len(within_sla) / len(delivered_latencies)) * 100,
            1,
        )

    return {
        "p50_latency": p50,
        "p95_latency": p95,
        "stuck_incidents": stuck_count,
        "stuck_rate": stuck_rate,
        "sla_rate": sla_rate,
    }
