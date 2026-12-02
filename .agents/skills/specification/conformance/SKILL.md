---
name: conformance
description: Compare .codex/ai_space/SPEC.md with the current repository and return an exhaustive list of material misalignments, or PASS when none remain. This is the outer convergence test for the orchestrator loop. SPEC.REVIEW == SPEC_REVIEW == conformance
---

# General conformance method

Compare the caller's authoritative requirements to the assigned product scope. Trace requirement coverage, public behaviour, interfaces, configuration, outputs, validation, edge cases, prohibited behaviour and unnecessary capabilities. Read actual implementations and execute representative checks when authorised. Record each misalignment with authority, expected behaviour, actual behaviour, exact evidence, severity and affected area. Distinguish missing evidence from observed nonconformance. Return PASS only when coverage is sufficient and no material discrepancy remains. Do not plan fixes.

## Specialised spec-convergence adapter

When invoked by the original convergence runner or explicitly asked for its full contract, read `references/convergence.md` and follow that contract in full. It owns the exact fields, evidence format and workflow-specific handoff. Do not apply those requirements to other callers.
