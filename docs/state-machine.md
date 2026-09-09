# State machine and permissions

| Current | Action | Next | Permitted role | Requirement |
|---|---|---|---|---|
| draft | submit | submitted | estimator | scope is ready |
| submitted | approve | approved | approver | independent review |
| submitted | reject | rejected | approver | reason required |
| rejected | revise | draft, version + 1 | estimator | address feedback |

No implicit transitions exist. Audit entries include actor, role, timestamp supplied by the caller, action, source/target state, and optional rationale. Production systems must derive actor/time from trusted identity and clock services rather than request payloads.
