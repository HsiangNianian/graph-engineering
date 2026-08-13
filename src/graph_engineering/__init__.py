"""Framework-neutral building blocks for graph engineering."""

from graph_engineering.models import (
    EdgeKind,
    EdgeSpec,
    GraphSpec,
    NodeKind,
    NodeSpec,
    SharedStateSpec,
    StateFieldSpec,
)
from graph_engineering.validation import ValidationIssue, ValidationReport, inspect_graph

__all__ = [
    "EdgeKind",
    "EdgeSpec",
    "GraphSpec",
    "NodeKind",
    "NodeSpec",
    "SharedStateSpec",
    "StateFieldSpec",
    "ValidationIssue",
    "ValidationReport",
    "inspect_graph",
]

__version__ = "0.1.0"
