import json
from pathlib import Path

from quote_workflow.cli import run


def test_cli_approves_and_renders_quote(tmp_path: Path) -> None:
    state = tmp_path / "approved.json"
    quote = tmp_path / "quote.json"
    assert (
        run(
            [
                "transition",
                "--estimate",
                "examples/estimate-v1.json",
                "--action",
                "approve",
                "--role",
                "approver",
                "--actor",
                "reviewer@example.invalid",
                "--at",
                "2026-01-15T12:00:00Z",
                "--output",
                str(state),
            ]
        )
        == 0
    )
    assert (
        run(["render", "--estimate", str(state), "--quote-id", "Q-001", "--output", str(quote)])
        == 0
    )
    assert json.loads(quote.read_text())["status"] == "issued"
