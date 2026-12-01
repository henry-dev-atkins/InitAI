---
name: assumption-audit
description: Identify implicit assumptions and challenge unsupported dependencies in reasoning or designs.
---

# Method

Trace the conclusion back to its premises. Separate explicit requirements, environmental assumptions, data assumptions, causal hypotheses and mathematical preconditions. For each premise identify its support, scope, whether it is necessary, and what breaks if false. Search for boundary cases, distribution shifts, missing quantifiers and circular arguments. Prioritise assumptions whose failure changes the decision and which can be cheaply checked. Return an assumption ledger with evidence, falsifier, impact and status; do not treat absence of contradictory evidence as proof.

## Invocation boundary

Use caller-provided objective, evidence and authority. Return the named result to the caller. Do not choose the next workflow stage or expand permissions. Report missing prerequisites explicitly.
