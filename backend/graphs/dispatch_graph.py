from typing import TypedDict, Dict, List, Any

from langgraph.graph import StateGraph, END

from backend.agents.distributor_agent import get_distributor_agent
from backend.graphs.monitoring_graph import run_monitoring_workflow

from backend.config import DISPATCH_PRIORITY, DISPATCH_MAX_RETRIES


class DispatchState(TypedDict, total=False):
    subject: str
    body: str
    severity: str
    translations: Dict[str, Dict[str, str]]
    platforms: List[str]
    planned_platforms: List[str]
    recipients: Dict[str, List[str]]
    correlation_id: str

    last_delivery: Dict[str, Any]
    delivery_attempts: List[Dict[str, Any]]
    monitor: Dict[str, Any]

    retry_counts: Dict[str, int]
    fallback_history: List[str]

    actor: str
    admin_id: int


def distributor_node(state: DispatchState):
    distributor = get_distributor_agent()

    result = distributor.send(
        platforms=state["platforms"],
        recipients=state["recipients"],
        subject=state["subject"],
        body=state["body"],
        translations=state.get("translations", {}),
        correlation_id=state["correlation_id"],
        actor=state.get("actor"),
        admin_id=state.get("admin_id"),
    )

    attempts = list(state.get("delivery_attempts", []))
    attempts.append(result)
    
    # Track which platform we just tried
    last_platform = state.get("platforms", ["email"])[0] if state.get("platforms") else "email"

    return {
        "last_delivery": result,
        "delivery_attempts": attempts,
        "last_platform": last_platform,
    }


def monitor_node(state: DispatchState):
    result = run_monitoring_workflow(
        correlation_id=state["correlation_id"],
        current_delivery=state.get("last_delivery"),
        planned_platforms=state.get("planned_platforms"),
    )

    return {
        "monitor": result,
    }


def retry_send_node(state: DispatchState):
    monitor = state.get("monitor", {}) or {}
    actions = monitor.get("actions", []) or []

    retry_counts = dict(state.get("retry_counts", {}) or {})
    recipients = dict(state.get("recipients", {}))

    retry_platforms = []

    for action in actions:
        if action.get("action") != "retry_send":
            continue

        target = action.get("target")
        if not target:
            continue

        if retry_counts.get(target, 0) >= DISPATCH_MAX_RETRIES:
            continue

        failed = (action.get("data", {}) or {}).get("recipients", [])

        if failed:
            recipients[target] = failed

        if recipients.get(target):
            retry_platforms.append(target)
            retry_counts[target] = retry_counts.get(target, 0) + 1

    if not retry_platforms:
        return {
            "retry_counts": retry_counts
        }

    return {
        "platforms": retry_platforms,
        "recipients": recipients,
        "retry_counts": retry_counts,
    }

def retry_available(state: DispatchState):
    monitor = state.get("monitor", {}) or {}
    actions = monitor.get("actions", []) or []
    retry_counts = state.get("retry_counts", {}) or {}

    for action in actions:
        if action.get("action") != "retry_send":
            continue

        target = action.get("target")
        if not target:
            continue

        if retry_counts.get(target, 0) < DISPATCH_MAX_RETRIES:
            return True

    return False


def _next_fallback_platform(state: DispatchState):
    recipients = state.get("recipients", {}) or {}
    fallback_history = set([p.lower() for p in (state.get("fallback_history", []) or [])])

    attempted = set()

    # include the recorded last_platform if available
    last_plat = state.get("last_platform")
    if isinstance(last_plat, str) and last_plat:
        attempted.add(last_plat.lower())

    for attempt in state.get("delivery_attempts", []) or []:
        if not attempt:
            continue

        # Preferred shape: attempt.results is a dict mapping platform -> result
        results = attempt.get("results", {}) or {}
        if isinstance(results, dict) and results:
            for platform in results.keys():
                if isinstance(platform, str) and platform:
                    attempted.add(platform.lower())
            continue

        # Legacy/alternate shape: attempt may have a single `platform` or `channel` field
        plat = attempt.get("platform") or attempt.get("channel")
        if isinstance(plat, str) and plat:
            attempted.add(plat.lower())
            continue

        # As a last resort, look for any DISPATCH_PRIORITY keys present in the attempt dict
        for candidate in DISPATCH_PRIORITY:
            if candidate in (attempt or {}):
                attempted.add(candidate.lower())

    blocked = attempted | fallback_history

    # Also avoid selecting platforms that were part of the original planned
    # platforms list (operator-selected). Those should not be chosen as
    # fallback targets because they were already intentionally requested.
    try:
        planned = set([p.lower() for p in (state.get("planned_platforms") or []) if isinstance(p, str)])
    except Exception:
        planned = set()

    blocked = blocked | planned

    for platform in DISPATCH_PRIORITY:
        if platform.lower() in blocked:
            continue

        if recipients.get(platform):
            return platform

    return None


def fallback_platform_node(state: DispatchState):
    fallback_platform = _next_fallback_platform(state)

    if not fallback_platform:
        return {}

    fallback_history = list(state.get("fallback_history", []) or [])

    if fallback_platform not in fallback_history:
        fallback_history.append(fallback_platform)

    return {
        "platforms": [fallback_platform],
        "fallback_history": fallback_history,
    }


def route_after_monitor(state: DispatchState):
    monitor = state.get("monitor", {}) or {}
    actions = monitor.get("actions", []) or []

    has_fallback = any(
        action.get("action") == "fallback_send"
        for action in actions
    )

    # Prefer executing a fallback platform before retrying the same channel.
    # This yields the sequence: primary -> fallback1 -> fallback2 -> ...
    if has_fallback and _next_fallback_platform(state):
        return "fallback_platform"

    if retry_available(state):
        return "retry_send"

    return END


def build_dispatch_graph():
    graph = StateGraph(DispatchState)

    graph.add_node("distributor", distributor_node)
    graph.add_node("monitor", monitor_node)
    graph.add_node("retry_send", retry_send_node)
    graph.add_node("fallback_platform", fallback_platform_node)

    graph.set_entry_point("distributor")

    graph.add_edge("distributor", "monitor")
    graph.add_conditional_edges(
        "monitor",
        route_after_monitor,
        {
            "retry_send": "retry_send",
            "fallback_platform": "fallback_platform",
            END: END,
        },
    )
    graph.add_edge("retry_send", "distributor")
    graph.add_edge("fallback_platform", "distributor")

    return graph.compile()