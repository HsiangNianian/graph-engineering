"""OpenAI Responses API adapter for generating GraphSpec proposals."""

from __future__ import annotations

from collections.abc import Sequence
from typing import Any

from openai import OpenAI, OpenAIError

from graph_engineering.config import Settings
from graph_engineering.models import GraphSpec

SYSTEM_INSTRUCTIONS = """You design framework-neutral organizations of agent loops.
Return one GraphSpec that makes node roles, shared-state reads and writes, entrypoints,
terminals, and every transition explicit. Conditional edge conditions are stable symbolic
predicate names evaluated by a runtime. Cycles are allowed when revision or recovery is
needed, but terminal paths and stop responsibilities must remain clear. Do not include
framework-specific classes, executable prompt text, credentials, or tool implementations.
"""


class GraphGenerationError(RuntimeError):
    """Raised when the model response does not contain a parsed GraphSpec."""


class OpenAIResponsesGraphAdapter:
    """Generate a validated graph proposal through the OpenAI Responses API."""

    def __init__(self, settings: Settings | None = None, client: Any | None = None) -> None:
        self.settings = settings or Settings()
        self._client = client

    @property
    def client(self) -> Any:
        if self._client is None:
            client_options: dict[str, Any] = {"api_key": self.settings.require_openai_api_key()}
            if self.settings.openai_base_url is not None:
                client_options["base_url"] = self.settings.openai_base_url
            self._client = OpenAI(**client_options)
        return self._client

    def generate(self, intent: str, *, constraints: Sequence[str] = ()) -> GraphSpec:
        """Compile a natural-language intent into a structurally validated graph proposal."""

        normalized_intent = intent.strip()
        if not normalized_intent:
            message = "intent must not be empty"
            raise ValueError(message)

        constraint_text = "\n".join(f"- {item.strip()}" for item in constraints if item.strip())
        user_input = f"Intent:\n{normalized_intent}"
        if constraint_text:
            user_input += f"\n\nConstraints:\n{constraint_text}"

        try:
            response = self.client.responses.parse(
                model=self.settings.openai_model,
                instructions=SYSTEM_INSTRUCTIONS,
                input=user_input,
                text_format=GraphSpec,
            )
        except OpenAIError as error:
            message = f"OpenAI Responses API request failed: {error}"
            raise GraphGenerationError(message) from error
        parsed = getattr(response, "output_parsed", None)
        if parsed is None:
            message = "OpenAI response did not contain a parsed GraphSpec"
            raise GraphGenerationError(message)
        if isinstance(parsed, GraphSpec):
            return parsed
        return GraphSpec.model_validate(parsed)
