from types import SimpleNamespace
from typing import Any

import pytest
from openai import OpenAIError

from graph_engineering.adapters import GraphGenerationError, OpenAIResponsesGraphAdapter
from graph_engineering.config import Settings
from graph_engineering.models import GraphSpec, NodeKind, NodeSpec


class FakeResponses:
    def __init__(self, parsed: object) -> None:
        self.parsed = parsed
        self.calls: list[dict[str, Any]] = []

    def parse(self, **kwargs: Any) -> SimpleNamespace:
        self.calls.append(kwargs)
        return SimpleNamespace(output_parsed=self.parsed)


class FakeClient:
    def __init__(self, parsed: object) -> None:
        self.responses = FakeResponses(parsed)


class FailingResponses:
    def parse(self, **kwargs: Any) -> SimpleNamespace:
        raise OpenAIError("service unavailable")


class FailingClient:
    responses = FailingResponses()


def proposed_graph() -> GraphSpec:
    return GraphSpec(
        name="proposal",
        description="A model-generated proposal.",
        nodes=(NodeSpec(id="worker", kind=NodeKind.AGENT, description="Does the work."),),
        entrypoints=("worker",),
        terminals=("worker",),
    )


def test_adapter_uses_responses_parse_with_graphspec() -> None:
    expected = proposed_graph()
    client = FakeClient(expected)
    settings = Settings(OPENAI_MODEL="test-model", _env_file=None)
    adapter = OpenAIResponsesGraphAdapter(settings=settings, client=client)

    actual = adapter.generate("Complete a reviewed task", constraints=["Stay within budget"])

    assert actual is expected
    call = client.responses.calls[0]
    assert call["model"] == "test-model"
    assert call["text_format"] is GraphSpec
    assert "Complete a reviewed task" in call["input"]
    assert "- Stay within budget" in call["input"]


def test_adapter_rejects_empty_intent_without_calling_api() -> None:
    client = FakeClient(proposed_graph())
    adapter = OpenAIResponsesGraphAdapter(
        settings=Settings(_env_file=None),
        client=client,
    )

    with pytest.raises(ValueError, match="intent must not be empty"):
        adapter.generate("   ")

    assert client.responses.calls == []


def test_adapter_rejects_a_missing_parsed_result() -> None:
    adapter = OpenAIResponsesGraphAdapter(
        settings=Settings(_env_file=None),
        client=FakeClient(None),
    )

    with pytest.raises(GraphGenerationError, match="did not contain"):
        adapter.generate("Build a valid graph")


def test_adapter_wraps_openai_errors_for_the_cli() -> None:
    adapter = OpenAIResponsesGraphAdapter(
        settings=Settings(_env_file=None),
        client=FailingClient(),
    )

    with pytest.raises(GraphGenerationError, match="Responses API request failed"):
        adapter.generate("Build a valid graph")
