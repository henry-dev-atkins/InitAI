---
name: define-goal
description: Identify the requested outcome, constraints, deliverables, non-goals and measurable acceptance criteria.
---

# Method

Extract the actual deliverable before selecting the process. Separate user requirements, observed current behaviour, inferred preferences and unresolved authority. For every requirement, state an observable acceptance condition and its negative case. A performance requirement needs a baseline, metric, workload and target; a research objective needs a question and acceptable uncertainty. Identify required invariants and explicitly excluded scope. If a decision is reversible and does not change product intent, record a provisional assumption; otherwise return the ambiguity. Rank acceptance conditions as required or optional. Return criteria with a concrete observation or test for each, constraints and unresolved questions. Never expand the user's objective to achieve a cleaner codebase.

## Invocation boundary

Use caller-provided objective, evidence and authority. Return the named result to the caller. Do not choose the next workflow stage or expand permissions. Report missing prerequisites explicitly.

When invoked as a graph goal stage, emit each criterion as `{id, criterion, required, verification}` with a stable unique local ID, an explicit boolean `required`, and the planned observable check. The gate must assess these exact IDs. Do not change acceptance conditions after observing a failed test.

For a required executable check in a graph, bind `verification` to `{type: "stage_check", node: "validate", check_id: "stable-check-id", expected: "pass"}` using the actual downstream test/validation node ID. Use textual verification for genuinely judgement-based obligations, not to bypass an executable check. On repeat or recovery reproduce the accepted criteria exactly; changing requirements needs a new authorised run.
