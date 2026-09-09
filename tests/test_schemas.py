import json
from pathlib import Path
from typing import Any

from jsonschema import Draft202012Validator

CASES = (
    ("schemas/rfq.schema.json", "examples/rfq.json"),
    ("schemas/estimate.schema.json", "examples/estimate-v1.json"),
)


def _load(path: str) -> dict[str, Any]:
    return json.loads(Path(path).read_text())  # type: ignore[no-any-return]


def test_synthetic_fixtures_match_machine_readable_contracts() -> None:
    for schema_path, fixture_path in CASES:
        validator = Draft202012Validator(_load(schema_path))
        validator.validate(_load(fixture_path))


def test_rendered_quote_matches_quote_contract() -> None:
    from quote_workflow.workflow import build_quote_payload

    estimate = _load("examples/estimate-v1.json")
    estimate["state"] = "approved"
    payload = build_quote_payload(estimate, quote_id="Q-SCHEMA")
    Draft202012Validator(_load("schemas/quote.schema.json")).validate(payload)
