---
name: assess-plan
description: Independently assess the correctness, elegance, feasibility and verification of a proposed plan.
---

# Method

Read the objective and actual plan independently. Reconstruct the intended end state and walk every proposed step through its consumers. Use $plan-desk-check, $plan-elegance, $parallel-safety and $change-impact-analysis when applicable. For correctness, scope, feasibility, completeness, elegance, regression risk and verification, identify exact supporting evidence or a specific defect. Elegance requires comparing a real alternative, not an unexplained yes/no. Check that validation demonstrates required behaviour, not just successful compilation. Verify every finding is covered and unrelated work excluded. Classify each criterion PASS, FAIL, UNCERTAIN or NOT_APPLICABLE with a reason. Return a verdict and actionable findings; never accept an unresolved required criterion.

## Invocation boundary

Use caller-provided objective, evidence and authority. Return the named result to the caller. Do not choose the next workflow stage or expand permissions. Report missing prerequisites explicitly.
