from typing import Any, Mapping


def run_graph_workflow(
    graph,
    state: Mapping[str, Any],
    *,
    run_name: str,
    metadata: dict | None = None,
):
    """
    Central wrapper for LangGraph execution.

    Keeps LangSmith run naming consistent across drafting, translation,
    dispatch, fallback, and monitoring workflows.
    """

    config = {
        "run_name": run_name,
    }

    if metadata:
        config["metadata"] = metadata

    return graph.invoke(
        dict(state),
        config=config,
    )