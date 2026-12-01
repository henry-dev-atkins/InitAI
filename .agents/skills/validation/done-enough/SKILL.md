---
name: done-enough
description: Evaluate the requested outcome against acceptance evidence.
---

# Method

Judge product readiness against the user's actual use case, not an idealised codebase. Identify the product's essential user journeys and exercise representative normal and failure cases on the real integrated artifact. Trace every explicit requirement to evidence; distinguish absence of proof from proof of absence. Classify remaining work as REQUIRED (blocks requested use, violates authority, or causes material safety/data/correctness risk), CONDITIONAL (depends on a deployment assumption) or OPTIONAL (polish, speculative scalability, provenance, internal elegance with no material user impact). Consider cost and value of further work and whether remaining risk is acceptable under the user's constraints. Reject mock-only success for a real deployment claim. Recommend COMPLETE only if required outcomes are supported and conditional blockers are resolved or explicitly outside scope. Return assessment, evidence, required work, optional work and decision; never lower an explicit requirement to stop sooner.

## Invocation boundary

Use caller-provided objective, evidence and authority. Return the named result to the caller. Do not choose the next workflow stage or expand permissions. Report missing prerequisites explicitly.

## Terminal assessment
Use the user's requested deliverable, not ideal code quality, as the authority. For a graph gate use the supplied criterion IDs and evidence references; do not replace them with easier checks. Classify residual work by whether the intended use would fail without it, whether it is conditionally necessary, or whether it is optional polish. Report required residual work in `remaining` and optional improvements in `remaining_optional`. A negative or inconclusive result is not an achieved outcome. Do not demand a new audit merely because additional improvements are possible.
