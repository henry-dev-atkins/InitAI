---
name: validate
description: Check actual outcomes against acceptance criteria using concrete evidence.
---

# Method

Derive checks from acceptance criteria and affected contracts, not implementation's own claims. Use $comprehensive-testing and $implementation-desk-check where relevant. Select representative normal, boundary, failure and regression cases; execute the real behaviour when possible, recording actual results and environment. Compare with expected outcomes and verify integrated state. Inspect changed paths and relevant consumers for unintended effects. A passing unit test cannot establish an untested system claim. Report each criterion PASS/FAIL/UNVERIFIED with evidence; identify blockers and distinguish test failure from inability to run. Return validation and explicit verdict, not a repair.

## Invocation boundary

Use caller-provided objective, evidence and authority. Return the named result to the caller. Do not choose the next workflow stage or expand permissions. Report missing prerequisites explicitly.
