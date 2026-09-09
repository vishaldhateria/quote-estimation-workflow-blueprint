# Data contracts

`schemas/` contains draft-2020-12 JSON Schemas for the synthetic RFQ, estimate, and quote payloads. RFQ records requested items and fictional requester context. Estimate records versioned commercial reasoning, line inputs, assumptions, exclusions, state, and audit. Quote is a deterministic projection: source references, normalized line values, total, scope statements, and inherited audit. Prices are illustrative strings parsed as decimals; no proprietary rates or formulas are present.
