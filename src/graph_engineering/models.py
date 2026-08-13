"""Framework-neutral domain models for explicit organizations of agent loops."""

from __future__ import annotations

import json
from enum import StrEnum
from typing import Self

from pydantic import BaseModel, ConfigDict, Field, field_validator, model_validator

IDENTIFIER_PATTERN = r"^[A-Za-z][A-Za-z0-9_.-]*$"
ConfigValue = str | int | float | bool | None


class FrozenModel(BaseModel):
    """Immutable, strict base model for portable graph contracts."""

    model_config = ConfigDict(extra="forbid", frozen=True, populate_by_name=True)


class NodeKind(StrEnum):
    """Portable execution roles without binding to a specific framework."""

    AGENT = "agent"
    TOOL = "tool"
    HUMAN = "human"
    ROUTER = "router"
    SUBGRAPH = "subgraph"
    TERMINAL = "terminal"


class EdgeKind(StrEnum):
    """Kinds of declared transitions between loops or execution roles."""

    TRANSITION = "transition"
    CONDITIONAL = "conditional"


class StateFieldSpec(FrozenModel):
    """A field in the shared state contract."""

    value_type: str = Field(alias="type", min_length=1)
    description: str = Field(min_length=1)
    required: bool = True
    default: ConfigValue = None


class SharedStateSpec(FrozenModel):
    """The named state fields that nodes may read and write."""

    fields: dict[str, StateFieldSpec] = Field(default_factory=dict)

    @field_validator("fields")
    @classmethod
    def validate_field_names(cls, fields: dict[str, StateFieldSpec]) -> dict[str, StateFieldSpec]:
        for name in fields:
            if (
                not name
                or not name[0].isalpha()
                or not all(character.isalnum() or character in "_.-" for character in name)
            ):
                message = f"invalid shared state field name: {name!r}"
                raise ValueError(message)
        return fields


class NodeSpec(FrozenModel):
    """One typed participant in a graph."""

    id: str = Field(pattern=IDENTIFIER_PATTERN)
    kind: NodeKind
    description: str = Field(min_length=1)
    reads: tuple[str, ...] = ()
    writes: tuple[str, ...] = ()
    config: dict[str, ConfigValue] = Field(default_factory=dict)

    @model_validator(mode="after")
    def reject_duplicate_state_references(self) -> Self:
        for label, names in (("reads", self.reads), ("writes", self.writes)):
            if len(names) != len(set(names)):
                message = f"node {self.id!r} contains duplicate {label} entries"
                raise ValueError(message)
        return self


class EdgeSpec(FrozenModel):
    """A declared transition; conditional edges choose their path at runtime."""

    source: str = Field(pattern=IDENTIFIER_PATTERN)
    target: str = Field(pattern=IDENTIFIER_PATTERN)
    kind: EdgeKind = EdgeKind.TRANSITION
    condition: str | None = None
    label: str | None = None
    priority: int = 0

    @model_validator(mode="after")
    def validate_condition_contract(self) -> Self:
        has_condition = self.condition is not None and bool(self.condition.strip())
        if self.kind is EdgeKind.CONDITIONAL and not has_condition:
            message = "conditional edges require a non-empty condition identifier"
            raise ValueError(message)
        if self.kind is EdgeKind.TRANSITION and self.condition is not None:
            message = "transition edges cannot declare a condition; use kind='conditional'"
            raise ValueError(message)
        return self

    def identity(self) -> tuple[str, str, EdgeKind, str | None, int]:
        """Return the fields that distinguish parallel routes."""

        return (self.source, self.target, self.kind, self.condition, self.priority)


class GraphSpec(FrozenModel):
    """A portable graph contract that deliberately permits cycles."""

    name: str = Field(pattern=IDENTIFIER_PATTERN)
    version: str = Field(default="0.1.0", min_length=1)
    description: str = Field(min_length=1)
    shared_state: SharedStateSpec = Field(default_factory=SharedStateSpec)
    nodes: tuple[NodeSpec, ...] = Field(min_length=1)
    edges: tuple[EdgeSpec, ...] = ()
    entrypoints: tuple[str, ...] = Field(min_length=1)
    terminals: tuple[str, ...] = ()
    metadata: dict[str, ConfigValue] = Field(default_factory=dict)

    @model_validator(mode="after")
    def validate_references(self) -> Self:
        node_ids = [node.id for node in self.nodes]
        if len(node_ids) != len(set(node_ids)):
            message = "node ids must be unique"
            raise ValueError(message)

        known_nodes = set(node_ids)
        for label, references in (("entrypoints", self.entrypoints), ("terminals", self.terminals)):
            unknown = sorted(set(references) - known_nodes)
            if unknown:
                message = f"unknown {label}: {', '.join(unknown)}"
                raise ValueError(message)
            if len(references) != len(set(references)):
                message = f"{label} must not contain duplicates"
                raise ValueError(message)

        edge_identities: set[tuple[str, str, EdgeKind, str | None, int]] = set()
        for edge in self.edges:
            unknown_endpoints = {edge.source, edge.target} - known_nodes
            if unknown_endpoints:
                message = f"edge references unknown nodes: {', '.join(sorted(unknown_endpoints))}"
                raise ValueError(message)
            if edge.identity() in edge_identities:
                message = f"duplicate edge route from {edge.source!r} to {edge.target!r}"
                raise ValueError(message)
            edge_identities.add(edge.identity())

        state_fields = set(self.shared_state.fields)
        for node in self.nodes:
            unknown_reads = set(node.reads) - state_fields
            unknown_writes = set(node.writes) - state_fields
            if unknown_reads or unknown_writes:
                unknown = sorted(unknown_reads | unknown_writes)
                message = f"node {node.id!r} references unknown state fields: {', '.join(unknown)}"
                raise ValueError(message)
        return self

    @classmethod
    def from_json(cls, document: str | bytes | bytearray) -> GraphSpec:
        """Parse and validate a JSON graph document."""

        return cls.model_validate(json.loads(document))

    def to_json(self, *, indent: int = 2) -> str:
        """Serialize the graph with its public field aliases."""

        return self.model_dump_json(indent=indent, by_alias=True)
