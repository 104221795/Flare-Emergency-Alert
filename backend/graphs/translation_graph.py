from typing import Dict, List, TypedDict

from langgraph.graph import END, StateGraph

from backend.agents.translator_agent import run_translator_agent
from backend.graphs.monitoring_graph import run_monitoring_workflow
from backend.workflows.graph_runner import run_graph_workflow


class TranslationState(TypedDict, total=False):
    subject: str
    body: str
    languages: List[str]
    correlation_id: str
    actor: str
    admin_id: int

    translations: Dict
    status: str
    confidence_score: float
    similarity_scores: Dict
    numeric_mismatches: Dict
    failed_languages: List[str]
    flagged: bool
    monitor: Dict


def translator_node(state: TranslationState):
    draft_message = {
        "subject": state["subject"],
        "body": state["body"],
    }

    kwargs = {}

    if state.get("actor") is not None:
        kwargs["actor"] = state.get("actor")

    if state.get("admin_id") is not None:
        kwargs["admin_id"] = state.get("admin_id")

    result = run_translator_agent(
        original_content=draft_message,
        target_langs=state.get("languages", []),
        correlation_id=state["correlation_id"],
        **kwargs,
    )

    return {
        "translations": result.get("translations", {}),
        "status": result.get("status", "failed"),
        "confidence_score": result.get("confidence_score", 0.0),
        "similarity_scores": result.get("similarity_scores", {}),
        "numeric_mismatches": result.get("numeric_mismatches", {}),
        "failed_languages": result.get("failed_languages", []),
        "flagged": result.get("flagged", False),
    }


def monitor_node(state: TranslationState):
    monitor_result = run_monitoring_workflow(
        correlation_id=state["correlation_id"],
    )

    return {
        "monitor": monitor_result,
    }


def build_translation_graph():
    graph = StateGraph(TranslationState)

    graph.add_node("translator", translator_node)
    graph.add_node("monitor", monitor_node)

    graph.set_entry_point("translator")

    graph.add_edge("translator", "monitor")
    graph.add_edge("monitor", END)

    return graph.compile()


def translate_alert_workflow(
    subject: str,
    body: str,
    languages: list[str],
    correlation_id: str,
    actor: str | None = None,
    admin_id: int | None = None,
) -> dict:
    graph = build_translation_graph()

    state = {
        "subject": subject,
        "body": body,
        "languages": languages,
        "correlation_id": correlation_id,
    }

    if actor is not None:
        state["actor"] = actor

    if admin_id is not None:
        state["admin_id"] = admin_id

    result = run_graph_workflow(
        graph,
        state,
        run_name="translation_graph",
        metadata={
            "workflow": "translation",
            "correlation_id": correlation_id,
        },
    )

    return {
        "translations": result.get("translations", {}),
        "status": result.get("status", "failed"),
        "confidence_score": result.get("confidence_score", 0.0),
        "similarity_scores": result.get("similarity_scores", {}),
        "numeric_mismatches": result.get("numeric_mismatches", {}),
        "failed_languages": result.get("failed_languages", []),
        "flagged": result.get("flagged", False),
        "monitor": result.get("monitor", {}),
    }