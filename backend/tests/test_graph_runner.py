from backend.workflows.graph_runner import run_graph_workflow


class FakeGraph:
    def __init__(self):
        self.state = None
        self.config = None

    def invoke(self, state, config=None):
        self.state = state
        self.config = config
        return {"ok": True}


def test_run_graph_workflow_passes_run_name_and_metadata():
    graph = FakeGraph()

    result = run_graph_workflow(
        graph,
        {"subject": "Alert"},
        run_name="dispatch_graph",
        metadata={
            "workflow": "dispatch",
            "correlation_id": "corr-1",
        },
    )

    assert result == {"ok": True}
    assert graph.state == {"subject": "Alert"}
    assert graph.config == {
        "run_name": "dispatch_graph",
        "metadata": {
            "workflow": "dispatch",
            "correlation_id": "corr-1",
        },
    }