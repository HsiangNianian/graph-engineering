from pathlib import Path

import pytest
from pydantic import ValidationError

from graph_engineering import (
    EdgeKind,
    EdgeSpec,
    GraphSpec,
    NodeKind,
    NodeSpec,
    SharedStateSpec,
    StateFieldSpec,
    inspect_graph,
)

EXAMPLE = Path(__file__).parents[1] / "examples" / "review-loop.json"


def test_example_accepts_a_cycle() -> None:
    graph = GraphSpec.from_json(EXAMPLE.read_text(encoding="utf-8"))

    report = inspect_graph(graph)

    assert report.is_valid
    assert graph.entrypoints == ("planner",)
    assert graph.terminals == ("done",)
    assert [issue.code for issue in report.issues] == ["cycles-present"]
    assert report.issues[0].nodes == ("implementer", "reviewer", "router")


def test_unknown_edge_endpoint_is_rejected() -> None:
    with pytest.raises(ValidationError, match="edge references unknown nodes: missing"):
        GraphSpec(
            name="invalid-graph",
            description="Contains an unresolved route.",
            nodes=(
                NodeSpec(
                    id="start",
                    kind=NodeKind.AGENT,
                    description="Starts the workflow.",
                ),
            ),
            edges=(EdgeSpec(source="start", target="missing"),),
            entrypoints=("start",),
        )


def test_unknown_state_access_is_rejected() -> None:
    with pytest.raises(ValidationError, match="references unknown state fields: absent"):
        GraphSpec(
            name="invalid-state",
            description="Contains an unresolved state field.",
            nodes=(
                NodeSpec(
                    id="worker",
                    kind=NodeKind.AGENT,
                    description="Reads missing state.",
                    reads=("absent",),
                ),
            ),
            entrypoints=("worker",),
        )


def test_conditional_edge_requires_a_predicate_name() -> None:
    with pytest.raises(ValidationError, match="conditional edges require"):
        EdgeSpec(
            source="router",
            target="worker",
            kind=EdgeKind.CONDITIONAL,
        )


def test_parallel_conditional_routes_are_distinct() -> None:
    graph = GraphSpec(
        name="parallel-routes",
        description="Two runtime outcomes connect the same nodes.",
        nodes=(
            NodeSpec(id="router", kind=NodeKind.ROUTER, description="Chooses a route."),
            NodeSpec(id="worker", kind=NodeKind.AGENT, description="Does the work."),
        ),
        edges=(
            EdgeSpec(
                source="router",
                target="worker",
                kind=EdgeKind.CONDITIONAL,
                condition="needs_work",
            ),
            EdgeSpec(
                source="router",
                target="worker",
                kind=EdgeKind.CONDITIONAL,
                condition="needs_rework",
            ),
        ),
        entrypoints=("router",),
    )

    assert len(graph.edges) == 2


def test_serialization_uses_public_state_type_name() -> None:
    graph = GraphSpec(
        name="serialization",
        description="Checks stable public JSON field names.",
        shared_state=SharedStateSpec(
            fields={
                "request": StateFieldSpec(
                    value_type="string",
                    description="The accepted request.",
                )
            }
        ),
        nodes=(
            NodeSpec(
                id="worker",
                kind=NodeKind.AGENT,
                description="Reads the request.",
                reads=("request",),
            ),
        ),
        entrypoints=("worker",),
    )

    assert '"type": "string"' in graph.to_json()
    assert "value_type" not in graph.to_json()
