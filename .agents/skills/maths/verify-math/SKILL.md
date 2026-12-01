---
name: verify-math
description: Check mathematical claims, quantifiers, assumptions, boundary cases and logical implications independently.
---

# Method

Read the original proposition independently of the proposed solution. Rewrite hypotheses and conclusion with explicit quantifiers. Check each inference, equality/inequality transformation, limiting operation, domain restriction, existence assertion and cited theorem's exact hypotheses. Look for circular reasoning, swapped quantifiers, unjustified genericity, omitted cases, uniformity assumptions and invalid exchanges of limits. Construct edge cases and attempt to falsify intermediate lemmas, not only the final claim. For a counterexample independently verify every hypothesis and the negated conclusion. Computational checks can establish a finite claim only if coverage and correctness are justified. Return verified statements, objections with exact locations, missing obligations and verdict (verified, invalid, incomplete, unresolved). Never repair a proof silently or accept a plausible conclusion because it is familiar.

## Invocation boundary

Use caller-provided objective, evidence and authority. Return the named result to the caller. Do not choose the next workflow stage or expand permissions. Report missing prerequisites explicitly.
