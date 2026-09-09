"""Role-aware, immutable estimate state machine and renderer."""

from __future__ import annotations

from copy import deepcopy
from decimal import ROUND_HALF_UP, Decimal
from typing import Any

Json = dict[str, Any]


class WorkflowError(ValueError):
    pass


TRANSITIONS = {
    ("draft", "submit"): ("submitted", {"estimator"}),
    ("submitted", "approve"): ("approved", {"approver"}),
    ("submitted", "reject"): ("rejected", {"approver"}),
    ("rejected", "revise"): ("draft", {"estimator"}),
}


def transition(
    estimate: Json, action: str, *, role: str, actor: str, at: str, reason: str | None = None
) -> Json:
    key = (str(estimate["state"]), action)
    if key not in TRANSITIONS:
        raise WorkflowError(f"Invalid transition: {key[0]} -> {action}")
    target, roles = TRANSITIONS[key]
    if role not in roles:
        raise WorkflowError(f"Role {role} is not permitted to {action}")
    if action == "reject" and not reason:
        raise WorkflowError("Rejection reason is required")
    result = deepcopy(estimate)
    result["state"] = target
    if action == "revise":
        result["version"] = int(result["version"]) + 1
    result.setdefault("audit", []).append(
        {
            "at": at,
            "actor": actor,
            "role": role,
            "action": action,
            "from": key[0],
            "to": target,
            "reason": reason,
        }
    )
    return result


def _money(value: Decimal) -> str:
    return str(value.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP))


def build_quote_payload(estimate: Json, *, quote_id: str) -> Json:
    if estimate.get("state") != "approved":
        raise WorkflowError("Only approved estimates can be rendered")
    lines = []
    total = Decimal("0")
    for index, line in enumerate(estimate["lines"], 1):
        amount = Decimal(str(line["quantity"])) * Decimal(str(line["unit_price"]))
        total += amount
        lines.append(
            {
                "line": index,
                "description": line["description"],
                "quantity": line["quantity"],
                "unit_price": _money(Decimal(str(line["unit_price"]))),
                "amount": _money(amount),
            }
        )
    return {
        "quote_id": quote_id,
        "source": {
            "estimate_id": estimate["id"],
            "estimate_version": estimate["version"],
            "rfq_id": estimate["rfq_id"],
        },
        "status": "issued",
        "currency": estimate["currency"],
        "lines": lines,
        "assumptions": list(estimate["assumptions"]),
        "exclusions": list(estimate["exclusions"]),
        "totals": {"grand_total": _money(total)},
        "audit": list(estimate.get("audit", [])),
    }
