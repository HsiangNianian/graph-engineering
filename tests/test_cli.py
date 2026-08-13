from pathlib import Path

from graph_engineering.cli import main

EXAMPLE = Path(__file__).parents[1] / "examples" / "review-loop.json"


def test_validate_command_reports_a_valid_cyclic_graph(capsys: object) -> None:
    exit_code = main(["validate", str(EXAMPLE)])

    assert exit_code == 0
    output = capsys.readouterr().out
    assert "Valid GraphSpec 'review-loop': 5 nodes, 5 edges." in output
    assert "INFO cycles-present" in output


def test_validate_command_returns_two_for_invalid_json(tmp_path: Path, capsys: object) -> None:
    invalid = tmp_path / "invalid.json"
    invalid.write_text("{", encoding="utf-8")

    exit_code = main(["validate", str(invalid)])

    assert exit_code == 2
    assert "error:" in capsys.readouterr().err


def test_strict_validation_fails_on_semantic_warnings(tmp_path: Path, capsys: object) -> None:
    warning_graph = tmp_path / "warning.json"
    warning_graph.write_text(
        """
        {
          "name": "warning",
          "description": "No terminal is declared.",
          "nodes": [
            {
              "id": "worker",
              "kind": "agent",
              "description": "Has no outgoing route."
            }
          ],
          "entrypoints": ["worker"]
        }
        """,
        encoding="utf-8",
    )

    exit_code = main(["validate", str(warning_graph), "--strict"])

    assert exit_code == 1
    assert "WARNING no-terminal" in capsys.readouterr().out
