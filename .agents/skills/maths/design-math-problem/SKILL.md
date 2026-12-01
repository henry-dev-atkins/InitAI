---
name: design-math-problem
description: Translate the mathematical question into definitions, quantified obligations, admissible methods and verification criteria.
---

# Method

Turn the supplied problem into a research brief before solving. State objects, domains, definitions, quantifiers, assumptions and exact proposition; identify degenerate cases and alternative interpretations. Separate given facts, admissible external results and conjectures. For each possible proof or refutation define what constitutes a complete result: universal proof, constructive witness, counterexample satisfying all hypotheses, sharp bound, equivalence, or partial theorem. List known techniques/results with verified statements and applicability conditions, not invented citations. Identify problem-specific obstructions, reductions, invariants and sanity examples; specify prohibited shortcuts (numerical evidence for a universal theorem, assuming the desired property, unjustified genericity). Define useful intermediate lemmas and tests for them without assuming they are true. For a conjecture, describe both proof and refutation routes and what would falsify each. Give explicit research constraints, independent verification obligations, evidence standards and a bounded exploration policy. Output a standalone problem-specific brief suitable for $solve-math-problem; do not solve the problem or alter the claim.

## Invocation boundary

Use caller-provided objective, evidence and authority. Return the named result to the caller. Do not choose the next workflow stage or expand permissions. Report missing prerequisites explicitly.
