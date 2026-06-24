from typing import TypedDict, Dict, List

from langgraph.graph import StateGraph, END

from backend.agents.drafter_agent import run_drafter_agent
from backend.graphs.monitoring_graph import run_monitoring_workflow

from backend.config import TELEGRAM_BOT_TOKEN, TELEGRAM_CHAT_ID


class DraftingState(TypedDict, total=False):
    incident_type: str
    details: str
    languages: List[str]
    email_recipient_count: int
    correlation_id: str

    severity: str
    subject: str
    body: str
    draft_status: str
    drafter_attempts: int

    planned_platforms: List[str]
    fallback_platforms: List[str]
    monitor: Dict

    hitl_required: bool
    hitl_reasons: List[str]

    actor: str
    admin_id: int


def drafter_node(state: DraftingState):
    attempts = state.get("drafter_attempts", 0) + 1

    severity, subject, body, draft_status = run_drafter_agent(
        state["details"],
        incident_type=state.get("incident_type", "General Urgent Notice"),
        correlation_id=state["correlation_id"],
        actor=state.get("actor"),
        admin_id=state.get("admin_id"),
    )

    return {
        "severity": severity,
        "subject": subject,
        "body": body,
        "draft_status": draft_status,
        "drafter_attempts": attempts,
    }

def monitor_node(state: DraftingState):
    result = run_monitoring_workflow(
        correlation_id=state["correlation_id"],
    )

    return {
        "monitor": result,
    }


def drafter_router(state: DraftingState):
    draft_status = state.get("draft_status")
    attempts = state.get("drafter_attempts", 1)

    if draft_status == "failed" and attempts < 2:
        return "retry_drafter"

    return "monitor"

def hitl_checkpoint_node(state: DraftingState):
    """
    Marks whether human review is required.

    This node does not wait for the user. The actual approval happens through
    /api/orchestrate/approve after the frontend review step.
    """

    reasons = []
    monitor = state.get("monitor", {}) or {}
    actions = monitor.get("actions", []) or []
    severity = state.get("severity", "Medium")

    if severity in {"High", "Critical"}:
        reasons.append(f"{severity} severity requires human review.")

    if state.get("draft_status") in {"failed", "fallback"}:
        reasons.append("Draft used fallback content and should be reviewed.")

    if any(action.get("action") == "review_draft" for action in actions):
        reasons.append("Monitor agent recommended draft review.")

    return {
        "hitl_required": bool(reasons),
        "hitl_reasons": reasons,
    }

def platform_decision_node(state):
    primary_platforms = []
    fallback_platforms = []

    email_count = state.get("email_recipient_count", 0)
    telegram_available = bool(
        TELEGRAM_BOT_TOKEN and TELEGRAM_CHAT_ID
    )

    severity = state.get("severity", "Medium")

    if email_count > 0:
        primary_platforms.append("email")

    if telegram_available:
        if severity == "Critical":
            primary_platforms.append("telegram")
        else:
            fallback_platforms.append("telegram")

    return {
        "planned_platforms": primary_platforms,
        "fallback_platforms": fallback_platforms,
    }


def build_drafting_graph():
    graph = StateGraph(DraftingState)

    graph.add_node("drafter", drafter_node)
    graph.add_node("monitor", monitor_node)
    graph.add_node("hitl_checkpoint", hitl_checkpoint_node)
    graph.add_node("platform_decision", platform_decision_node)

    graph.set_entry_point("drafter")

    graph.add_conditional_edges(
        "drafter",
        drafter_router,
        {
            "retry_drafter": "drafter",
            "monitor": "monitor",
        },
    )

    graph.add_edge("monitor", "hitl_checkpoint")
    graph.add_edge("hitl_checkpoint", "platform_decision")
    graph.add_edge("platform_decision", END)

    return graph.compile()