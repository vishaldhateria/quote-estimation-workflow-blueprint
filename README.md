# Quote Estimation Workflow Blueprint

> **NOT APPROVED FOR PUBLIC RELEASE** — synthetic portfolio artifact under review.

An executable, vendor-neutral reference for governing a fictional RFQ-to-estimate-to-quote lifecycle. It demonstrates machine-readable contracts, immutable versions, role-based state transitions, rejection feedback, audit history, and deterministic commercial document payloads. It is original example code—not a deployed quoting system or a proprietary pricing model.

## Design principles

- **Separate artifacts:** RFQ captures demand; estimate records internal reasoning; quote is a controlled projection.
- **Make scope explicit:** assumptions and exclusions survive into the quote payload.
- **Version revisions:** rejection followed by revision increments the estimate version.
- **Enforce least privilege:** estimators submit/revise; approvers approve/reject.
- **Retain decisions:** every transition appends actor, role, time, action, source/target state, and reason.
- **Render deterministically:** decimal arithmetic, stable line ordering, and sorted JSON keys produce reproducible documents.

## Architecture

`RFQ` → draft estimate → submitted → approved or rejected → revised version. Only an approved estimate renders a quote. See [architecture](docs/architecture.md), [state and permissions](docs/state-machine.md), and [contracts](docs/data-contracts.md).

## Quick start

```bash
uv sync --extra dev
uv run quote-flow transition \
  --estimate examples/estimate-v1.json --action approve \
  --role approver --actor reviewer@example.invalid \
  --at 2026-01-15T12:00:00Z --output generated/approved.json
uv run quote-flow render --estimate generated/approved.json \
  --quote-id Q-001 --output generated/quote.json
```

## Quality gates

```bash
uv run pytest -q
uv run ruff check --no-cache .
uv run mypy --strict --cache-dir /tmp/quote-mypy
uv run python scripts/scan_secrets.py
```

## Scope and limitations

This educational workflow is offline and in-memory. It has no taxes, discounts, exchange rates, electronic signatures, identity provider, database, or proprietary pricing formula. All parties, IDs, email domains, dates, quantities, and prices are fictional.
