---
name: plan
description: Create one implementation-ready plan for one selected workstream. The plan fixes WHAT is authorised while leaving the implementation agent freedom over HOW to execute it safely.
---

# General planning method

Plan one cohesive objective. Establish the intended durable outcome, authority, affected files, dependencies, contracts and protected invariants. Walk the proposed change through its downstream consumers. Consider a simpler complete alternative and explain the trade-off. Prefer a coherent end state over a minimum diff; avoid support-only churn and speculative abstractions. Order independently verifiable steps, give exact behavioural checks and state what each proves. Identify off-limits scope, assumptions and what invalidates the plan. For substantive planning use `$first-principles`, `$plan-elegance` and `$code-style` as applicable; challenge each requirement and abstraction, test downstream consequences, check for defects and specification misalignment, and use adversarial evaluation proportionate to the risk. Preserve independent review when requested or material. Do not implement or dispatch work. Return outcome, scope, ordered steps, verification, risks and trade-offs.

## Specialised spec-convergence adapter

When invoked for specification convergence or explicitly asked for its full contract, read `references/convergence.md` and follow that contract in full. It owns the exact fields, evidence format and workflow-specific handoff. Do not apply those requirements to other callers.
