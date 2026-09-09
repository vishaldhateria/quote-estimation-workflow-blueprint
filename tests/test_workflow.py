import pytest

from quote_workflow.workflow import WorkflowError, build_quote_payload, transition

ESTIMATE = {
    "id": "EST-001",
    "rfq_id": "RFQ-001",
    "version": 1,
    "state": "submitted",
    "currency": "USD",
    "lines": [{"description": "Synthetic panel", "quantity": 2, "unit_price": "125.00"}],
    "assumptions": ["Site access during standard hours"],
    "exclusions": ["Permitting fees"],
    "audit": [],
}


def test_approved_estimate_produces_deterministic_quote_payload() -> None:
    approved = transition(
        ESTIMATE,
        "approve",
        role="approver",
        actor="reviewer@example.invalid",
        at="2026-01-15T12:00:00Z",
    )
    payload = build_quote_payload(approved, quote_id="Q-001")
    assert approved["state"] == "approved"
    assert payload["totals"]["grand_total"] == "250.00"
    assert payload == build_quote_payload(approved, quote_id="Q-001")
    assert payload["assumptions"] == ESTIMATE["assumptions"]


def test_unauthorized_role_cannot_approve() -> None:
    with pytest.raises(WorkflowError, match="not permitted"):
        transition(
            ESTIMATE,
            "approve",
            role="estimator",
            actor="author@example.invalid",
            at="2026-01-15T12:00:00Z",
        )


def test_rejection_requires_reason_and_records_audit() -> None:
    with pytest.raises(WorkflowError, match="reason"):
        transition(
            ESTIMATE,
            "reject",
            role="approver",
            actor="reviewer@example.invalid",
            at="2026-01-15T12:00:00Z",
        )
    rejected = transition(
        ESTIMATE,
        "reject",
        role="approver",
        actor="reviewer@example.invalid",
        at="2026-01-15T12:00:00Z",
        reason="Clarify synthetic scope",
    )
    assert rejected["state"] == "rejected"
    assert rejected["audit"][-1]["reason"] == "Clarify synthetic scope"


def test_revision_increments_version_and_returns_to_draft() -> None:
    rejected = {**ESTIMATE, "state": "rejected"}
    revised = transition(
        rejected,
        "revise",
        role="estimator",
        actor="author@example.invalid",
        at="2026-01-16T12:00:00Z",
    )
    assert (revised["state"], revised["version"]) == ("draft", 2)


def test_invalid_state_transition_is_rejected() -> None:
    with pytest.raises(WorkflowError, match="Invalid transition"):
        transition(
            {**ESTIMATE, "state": "draft"},
            "approve",
            role="approver",
            actor="reviewer@example.invalid",
            at="2026-01-15T12:00:00Z",
        )


def test_money_rounds_deterministically() -> None:
    approved = {
        **ESTIMATE,
        "state": "approved",
        "lines": [{"description": "Fractional", "quantity": 3, "unit_price": "0.335"}],
    }
    assert build_quote_payload(approved, quote_id="Q-002")["totals"]["grand_total"] == "1.01"
