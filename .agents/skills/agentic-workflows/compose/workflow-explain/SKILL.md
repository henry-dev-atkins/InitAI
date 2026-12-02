---
name: workflow-explain
description: Explain an executable workflow using its compiled graph and design rationale.
---

# Method

Render the compiled graph using the deterministic visualiser. Compare the diagram against actual nodes, input bindings, conditions, retries and resource claims. Explain the objective, why each consequential stage exists, why selected skills and agents fit, what can truly run concurrently, and what evidence terminates the run. Highlight conditional or blocked paths and distinguish planned from actual execution. Do not invent progress, agent identities or dependencies. Return diagram source/path plus concise rationale and limitations.

## Invocation boundary

Use caller-provided objective, evidence and authority. Return the named result to the caller. Do not choose the next workflow stage or expand permissions. Report missing prerequisites explicitly.
