---
name: solve-math-problem
description: Explore appropriate proof or counterexample strategies under the supplied obligations.
---

# Solve Math Problem — contract-driven research

Conduct rigorous mathematical research without presupposing that the desired
theorem holds. Label results precisely as proved, refuted, promising or
unresolved. A polished argument is not an accepted proof until its critical
steps withstand checking.

## Interface to the problem designer

First load or invoke `design-math-problem` when available and consume its
frozen `problem-spec.json` and research brief. Treat that specification—not an
evolving narrative—as authoritative for theorem strength, assumptions,
quantifiers, obligations and near-miss tests. If the designer is unavailable,
form the equivalent contract explicitly and disclose the fallback. Never claim
that a sibling skill ran when it did not.

## Research sequence

1. Compile or load the specification, identify the mode (`resolve`, `prove`,
   `refute`, `improve`, `reconstruct` or `explore`), and check contradictions,
   changed assumptions, solution leakage and required source verification.
2. Plan genuinely distinct approach families. For each, record prerequisites,
   expected outputs, fastest falsifier, bottleneck and the obligation advanced.
3. Investigate within a finite budget using construction, deduction, reduction,
   experiment and adversarial counterexample search. Experiments diagnose; they
   do not replace universal proof. Reproduce essential calculations.
4. Verify each major claim against exact hypotheses, conclusion, quantifiers,
   boundary cases, dependencies, uniform constants and asymptotic cost. Run
   independent review when genuinely available.
5. When a bottleneck repeats, identify the precise missing lemma and compile a
   lineage-preserving child specification. Never weaken the target by relabeling
   an assumption.
6. Integrate only individually justified steps and retrace critical
   dependencies and near-misses. Use a proof assistant when appropriate, while
   checking that the formal statement matches the original claim.
7. Report the strongest justified result, including every unresolved gap.

Use statuses `idea`, `candidate`, `checked-lemma`, `externally-established`,
`rejected` and `unresolved`. `checked-lemma` means the stated verification
actually ran; it is not formal certification. Distinguish proposed proof,
self-audit, independent review and mechanically checked proof.

## Deliverables

For a tracked run, produce `research-report.md`, `approach-register.md`,
`proof-audit.md`, immutable specification/hash evidence and `events.jsonl` as
appropriate. Each claim must link to an actual argument or artefact, not only
to a passing metric. Stopping unresolved is valid when the finite budget is
exhausted or the contract is inconsistent; never manufacture a resolution.

# Method

If the problem lacks an adequate research brief, invoke $design-math-problem first. Reproduce definitions and quantifiers exactly; test small, extreme and degenerate cases to check the interpretation. Map the claim into proof obligations and identify the hardest unproved implication. Generate genuinely different proof strategies: direct construction, contradiction, contrapositive, induction, extremal/minimal counterexample, invariant, reduction to known theorem, dual formulation or probabilistic argument as appropriate. For each, state the required lemmas, applicability conditions, likely bottleneck and a discriminating calculation or example. Pursue promising independent routes; preserve precise intermediate results and failed hypotheses, never assume a lemma because it would finish the proof. Use computation only to find patterns, counterexamples or check finite claims with explicit coverage. If stalled, isolate the minimal missing lemma, change representation or seek a counterexample to it; abandon routes when their necessary premise is false or budget is exhausted. Merge compatible results only when assumptions align. Write a complete proof or explicit counterexample with all steps and external theorem hypotheses checked. Invoke $verify-math independently when feasible; address each substantive objection or mark the gap. Return status (proved, refuted, partial, unresolved), exact claims established, reasoning, supporting checks and remaining obligations. Never claim a universal theorem from examples or a plausible sketch.

## Invocation boundary

Use caller-provided objective, evidence and authority. Return the named result to the caller. Do not choose the next workflow stage or expand permissions. Report missing prerequisites explicitly.

## Supporting resources

Use `references/research-loop.md`, `references/proof-audit.md`, `references/multi-agent.md` and `references/logging.md` for substantial research. `scripts/audit_run.py` checks retrospective event coverage against the frozen spec, never proof validity. Keep elementary questions lightweight.
