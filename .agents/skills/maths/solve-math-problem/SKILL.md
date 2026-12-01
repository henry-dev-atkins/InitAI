---
name: solve-math-problem
description: Explore appropriate proof or counterexample strategies under the supplied obligations.
---

# Method

If the problem lacks an adequate research brief, invoke $design-math-problem first. Reproduce definitions and quantifiers exactly; test small, extreme and degenerate cases to check the interpretation. Map the claim into proof obligations and identify the hardest unproved implication. Generate genuinely different proof strategies: direct construction, contradiction, contrapositive, induction, extremal/minimal counterexample, invariant, reduction to known theorem, dual formulation or probabilistic argument as appropriate. For each, state the required lemmas, applicability conditions, likely bottleneck and a discriminating calculation or example. Pursue promising independent routes; preserve precise intermediate results and failed hypotheses, never assume a lemma because it would finish the proof. Use computation only to find patterns, counterexamples or check finite claims with explicit coverage. If stalled, isolate the minimal missing lemma, change representation or seek a counterexample to it; abandon routes when their necessary premise is false or budget is exhausted. Merge compatible results only when assumptions align. Write a complete proof or explicit counterexample with all steps and external theorem hypotheses checked. Invoke $verify-math independently when feasible; address each substantive objection or mark the gap. Return status (proved, refuted, partial, unresolved), exact claims established, reasoning, supporting checks and remaining obligations. Never claim a universal theorem from examples or a plausible sketch.

## Invocation boundary

Use caller-provided objective, evidence and authority. Return the named result to the caller. Do not choose the next workflow stage or expand permissions. Report missing prerequisites explicitly.
