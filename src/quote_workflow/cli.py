"""Command-line interface."""

import argparse
import json
from collections.abc import Sequence
from pathlib import Path
from typing import Any, cast

from .workflow import build_quote_payload, transition


def _load(path: str) -> dict[str, Any]:
    return cast(dict[str, Any], json.loads(Path(path).read_text()))


def _write(path: str, payload: object) -> None:
    Path(path).write_text(json.dumps(payload, indent=2, sort_keys=True) + "\n")


def run(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="quote-flow")
    sub = parser.add_subparsers(dest="command", required=True)
    change = sub.add_parser("transition")
    for flag in ("estimate", "action", "role", "actor", "at", "output"):
        change.add_argument(f"--{flag}", required=True)
    change.add_argument("--reason")
    render = sub.add_parser("render")
    for flag in ("estimate", "quote-id", "output"):
        render.add_argument(f"--{flag}", required=True)
    args = parser.parse_args(argv)
    if args.command == "transition":
        payload = transition(
            _load(args.estimate),
            args.action,
            role=args.role,
            actor=args.actor,
            at=args.at,
            reason=args.reason,
        )
    else:
        payload = build_quote_payload(_load(args.estimate), quote_id=args.quote_id)
    _write(args.output, payload)
    print(args.output)
    return 0


def main() -> None:
    raise SystemExit(run())
