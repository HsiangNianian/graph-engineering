"""Command-line interface for validating and generating graph specifications."""

from __future__ import annotations

import argparse
import json
import sys
from collections.abc import Sequence
from pathlib import Path

from pydantic import ValidationError

from graph_engineering.adapters import GraphGenerationError, OpenAIResponsesGraphAdapter
from graph_engineering.models import GraphSpec
from graph_engineering.validation import IssueSeverity, inspect_graph


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="graph-engineering",
        description="Define and inspect framework-neutral organizations of agent loops.",
    )
    subparsers = parser.add_subparsers(dest="command", required=True)

    validate_parser = subparsers.add_parser("validate", help="validate a GraphSpec JSON file")
    validate_parser.add_argument("path", type=Path)
    validate_parser.add_argument(
        "--strict",
        action="store_true",
        help="return a failing exit status when semantic warnings are present",
    )
    validate_parser.add_argument("--json", action="store_true", help="emit the report as JSON")

    generate_parser = subparsers.add_parser(
        "generate", help="generate a GraphSpec through the OpenAI Responses API"
    )
    generate_parser.add_argument("intent", help="the outcome the graph should organize")
    generate_parser.add_argument(
        "--constraint",
        "-c",
        action="append",
        default=[],
        help="a constraint to include; may be repeated",
    )
    generate_parser.add_argument("--output", "-o", type=Path)
    return parser


def load_graph(path: Path) -> GraphSpec:
    """Read and validate a GraphSpec JSON document."""

    return GraphSpec.from_json(path.read_text(encoding="utf-8"))


def _validate(path: Path, *, strict: bool, emit_json: bool) -> int:
    graph = load_graph(path)
    report = inspect_graph(graph)
    warnings = [issue for issue in report.issues if issue.severity is IssueSeverity.WARNING]

    if emit_json:
        payload = report.model_dump(mode="json")
        payload["is_valid"] = report.is_valid
        print(json.dumps(payload, indent=2))
    else:
        print(
            f"Valid GraphSpec {graph.name!r}: {report.node_count} nodes, {report.edge_count} edges."
        )
        for issue in report.issues:
            suffix = f" [{', '.join(issue.nodes)}]" if issue.nodes else ""
            print(f"{issue.severity.value.upper()} {issue.code}: {issue.message}{suffix}")

    return 1 if strict and warnings else 0


def _generate(intent: str, *, constraints: list[str], output: Path | None) -> int:
    graph = OpenAIResponsesGraphAdapter().generate(intent, constraints=constraints)
    document = graph.to_json() + "\n"
    if output is None:
        print(document, end="")
    else:
        output.parent.mkdir(parents=True, exist_ok=True)
        output.write_text(document, encoding="utf-8")
        print(f"Wrote GraphSpec to {output}")
    return 0


def main(argv: Sequence[str] | None = None) -> int:
    """Run the command-line interface and return a process exit code."""

    args = build_parser().parse_args(list(argv) if argv is not None else None)
    try:
        if args.command == "validate":
            return _validate(args.path, strict=args.strict, emit_json=args.json)
        if args.command == "generate":
            return _generate(args.intent, constraints=args.constraint, output=args.output)
    except (
        OSError,
        json.JSONDecodeError,
        ValidationError,
        ValueError,
        GraphGenerationError,
    ) as error:
        print(f"error: {error}", file=sys.stderr)
        return 2
    return 2


if __name__ == "__main__":
    raise SystemExit(main())
