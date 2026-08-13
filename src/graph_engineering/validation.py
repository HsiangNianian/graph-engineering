"""Semantic inspection for a structurally valid graph specification."""

from __future__ import annotations

from collections import defaultdict, deque
from enum import StrEnum

from pydantic import BaseModel, ConfigDict

from graph_engineering.models import GraphSpec


class IssueSeverity(StrEnum):
    """Severity levels emitted by semantic inspection."""

    ERROR = "error"
    WARNING = "warning"
    INFO = "info"


class ValidationIssue(BaseModel):
    """One actionable finding from graph inspection."""

    model_config = ConfigDict(frozen=True)

    severity: IssueSeverity
    code: str
    message: str
    nodes: tuple[str, ...] = ()


class ValidationReport(BaseModel):
    """A summary that keeps warnings distinct from structural validity."""

    model_config = ConfigDict(frozen=True)

    graph_name: str
    node_count: int
    edge_count: int
    issues: tuple[ValidationIssue, ...] = ()

    @property
    def is_valid(self) -> bool:
        return all(issue.severity is not IssueSeverity.ERROR for issue in self.issues)


def inspect_graph(graph: GraphSpec) -> ValidationReport:
    """Inspect reachability and lifecycle hints without rejecting valid cycles."""

    adjacency: dict[str, list[str]] = defaultdict(list)
    outgoing: set[str] = set()
    for edge in graph.edges:
        adjacency[edge.source].append(edge.target)
        outgoing.add(edge.source)

    issues: list[ValidationIssue] = []
    reachable = _reachable_nodes(adjacency, graph.entrypoints)
    unreachable = tuple(sorted({node.id for node in graph.nodes} - reachable))
    if unreachable:
        issues.append(
            ValidationIssue(
                severity=IssueSeverity.WARNING,
                code="unreachable-nodes",
                message="Nodes cannot be reached from any declared entrypoint.",
                nodes=unreachable,
            )
        )

    terminal_set = set(graph.terminals)
    dead_ends = tuple(
        sorted(
            node.id
            for node in graph.nodes
            if node.id not in outgoing and node.id not in terminal_set
        )
    )
    if dead_ends:
        issues.append(
            ValidationIssue(
                severity=IssueSeverity.WARNING,
                code="undeclared-dead-ends",
                message="Nodes have no outgoing edge but are not declared as terminals.",
                nodes=dead_ends,
            )
        )

    terminals_with_routes = tuple(sorted(terminal_set & outgoing))
    if terminals_with_routes:
        issues.append(
            ValidationIssue(
                severity=IssueSeverity.WARNING,
                code="terminal-has-outgoing-route",
                message=(
                    "Declared terminals have outgoing routes; runtimes should define precedence."
                ),
                nodes=terminals_with_routes,
            )
        )

    if not graph.terminals:
        issues.append(
            ValidationIssue(
                severity=IssueSeverity.WARNING,
                code="no-terminal",
                message="No terminal node is declared; a runtime needs an external stop policy.",
            )
        )

    cycle_nodes = _nodes_in_cycles(adjacency, tuple(node.id for node in graph.nodes))
    if cycle_nodes:
        issues.append(
            ValidationIssue(
                severity=IssueSeverity.INFO,
                code="cycles-present",
                message="Cycles are allowed and require runtime budgets or stop conditions.",
                nodes=cycle_nodes,
            )
        )

    return ValidationReport(
        graph_name=graph.name,
        node_count=len(graph.nodes),
        edge_count=len(graph.edges),
        issues=tuple(issues),
    )


def _reachable_nodes(adjacency: dict[str, list[str]], entrypoints: tuple[str, ...]) -> set[str]:
    visited: set[str] = set()
    queue = deque(entrypoints)
    while queue:
        node = queue.popleft()
        if node in visited:
            continue
        visited.add(node)
        queue.extend(adjacency[node])
    return visited


def _nodes_in_cycles(adjacency: dict[str, list[str]], nodes: tuple[str, ...]) -> tuple[str, ...]:
    """Return nodes belonging to strongly connected components that contain a cycle."""

    index = 0
    indices: dict[str, int] = {}
    lowlinks: dict[str, int] = {}
    stack: list[str] = []
    on_stack: set[str] = set()
    cycle_nodes: set[str] = set()

    def visit(node: str) -> None:
        nonlocal index
        indices[node] = index
        lowlinks[node] = index
        index += 1
        stack.append(node)
        on_stack.add(node)

        for target in adjacency[node]:
            if target not in indices:
                visit(target)
                lowlinks[node] = min(lowlinks[node], lowlinks[target])
            elif target in on_stack:
                lowlinks[node] = min(lowlinks[node], indices[target])

        if lowlinks[node] != indices[node]:
            return

        component: list[str] = []
        while stack:
            member = stack.pop()
            on_stack.remove(member)
            component.append(member)
            if member == node:
                break
        if len(component) > 1 or node in adjacency[node]:
            cycle_nodes.update(component)

    for node in nodes:
        if node not in indices:
            visit(node)
    return tuple(sorted(cycle_nodes))
