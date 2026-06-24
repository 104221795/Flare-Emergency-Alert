from typing import Any, Dict, List, TypedDict

from langgraph.graph import END, StateGraph

from backend.agents.monitor_agent import run_monitor_agent
from backend.infrastructure.audit_logger import get_logs
from backend.workflows.graph_runner import run_graph_workflow


class MonitoringState(TypedDict, total=False):
    correlation_id: str
    logs: List[Dict[str, Any]]
    current_delivery: Dict[str, Any]
    planned_platforms: List[str]
    monitor: Dict[str, Any]


def load_logs_node(state: MonitoringState):
    if state.get("logs") is not None:
        return {
            "logs": state.get("logs") or [],
        }

    return {
        "logs": get_logs(correlation_id=state["correlation_id"]),
    }


def monitor_node(state: MonitoringState):
    result = run_monitor_agent(
        state.get("logs", []),
        current_delivery=state.get("current_delivery"),
        planned_platforms=state.get("planned_platforms"),
    )

    return {
        "monitor": result,
    }


def build_monitoring_graph():
    graph = StateGraph(MonitoringState)

    graph.add_node("load_logs", load_logs_node)
    graph.add_node("monitor", monitor_node)

    graph.set_entry_point("load_logs")

    graph.add_edge("load_logs", "monitor")
    graph.add_edge("monitor", END)

    return graph.compile()


def run_monitoring_workflow(
    correlation_id: str,
    current_delivery: dict | None = None,
    logs: list[dict] | None = None,
    planned_platforms: list[str] | None = None,
) -> dict:
    graph = build_monitoring_graph()

    state = {
        "correlation_id": correlation_id,
    }

    if current_delivery is not None:
        state["current_delivery"] = current_delivery

    if logs is not None:
        state["logs"] = logs

    if planned_platforms is not None:
        state["planned_platforms"] = planned_platforms

    result = run_graph_workflow(
        graph,
        state,
        run_name="monitoring_graph",
        metadata={
            "workflow": "monitoring",
            "correlation_id": correlation_id,
        },
    )

    return result.get("monitor", {})