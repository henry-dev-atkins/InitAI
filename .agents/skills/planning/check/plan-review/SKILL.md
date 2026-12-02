---
name: plan-review
description: Independently review one workstream plan for spec alignment, completeness, scope, validation and implementation clarity. Return ACCEPT, REJECT or BLOCKED.
---

# General review method

Review the actual plan against the supplied objective, authority, repository state and scope. Independently trace consumers and contracts, check coverage of requirements, executable order, dependencies, parallel safety, protected invariants and meaningful behavioural validation. Compare a simpler coherent alternative and justify the judgement. Reject missing or contradictory evidence, broad scope, speculative infrastructure, unsupported completion claims and reliance on a later repair. Return ACCEPT, REJECT or BLOCKED with concrete findings and evidence for each applicable criterion; never rewrite the plan during review.

## Specialised spec-convergence adapter

When invoked by the original convergence runner or explicitly asked for its full contract, read `references/convergence.md` and follow that contract in full. It owns the exact fields, evidence format and workflow-specific handoff. Do not apply those requirements to other callers.
