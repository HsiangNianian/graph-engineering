from graph_engineering import EdgeSpec, GraphSpec, NodeKind, NodeSpec, inspect_graph


def test_inspection_reports_warnings_without_invalidating_the_schema() -> None:
    graph = GraphSpec(
        name="incomplete-lifecycle",
        description="A valid experiment with lifecycle warnings.",
        nodes=(
            NodeSpec(id="start", kind=NodeKind.AGENT, description="Starts."),
            NodeSpec(id="dead-end", kind=NodeKind.AGENT, description="Has no exit."),
            NodeSpec(id="unreachable", kind=NodeKind.AGENT, description="Cannot be reached."),
        ),
        edges=(EdgeSpec(source="start", target="dead-end"),),
        entrypoints=("start",),
    )

    report = inspect_graph(graph)

    assert report.is_valid
    assert [issue.code for issue in report.issues] == [
        "unreachable-nodes",
        "undeclared-dead-ends",
        "no-terminal",
    ]
    assert report.issues[0].nodes == ("unreachable",)
    assert report.issues[1].nodes == ("dead-end", "unreachable")


def test_self_loop_is_reported_as_a_cycle() -> None:
    graph = GraphSpec(
        name="self-loop",
        description="A node may revisit itself.",
        nodes=(NodeSpec(id="worker", kind=NodeKind.AGENT, description="Retries."),),
        edges=(EdgeSpec(source="worker", target="worker"),),
        entrypoints=("worker",),
    )

    report = inspect_graph(graph)

    cycle = next(issue for issue in report.issues if issue.code == "cycles-present")
    assert cycle.nodes == ("worker",)
