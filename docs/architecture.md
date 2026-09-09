# Architecture

The workflow separates intake, internal reasoning, approval, and customer-facing projection. JSON fixtures represent the contracts. A pure state-transition function deep-copies the current estimate and appends audit history. A renderer accepts only an approved estimate, computes line totals with decimal arithmetic, and preserves scope assumptions/exclusions. The CLI is a local adapter; persistence and identity are deliberately absent.

## Failure model

Invalid transitions, unauthorized roles, rejection without rationale, and rendering before approval fail closed. Inputs should be schema-validated at integration boundaries; this compact reference keeps runtime dependencies at zero and verifies supplied fixtures in tests.
