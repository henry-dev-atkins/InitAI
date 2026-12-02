---
name: design-math-problem
description: Translate the mathematical question into definitions, quantified obligations, admissible methods and verification criteria.
---

# Method

Turn the supplied problem into a research brief before solving. State objects, domains, definitions, quantifiers, assumptions and exact proposition; identify degenerate cases and alternative interpretations. Separate given facts, admissible external results and conjectures. For each possible proof or refutation define what constitutes a complete result: universal proof, constructive witness, counterexample satisfying all hypotheses, sharp bound, equivalence, or partial theorem. List known techniques/results with verified statements and applicability conditions, not invented citations. Identify problem-specific obstructions, reductions, invariants and sanity examples; specify prohibited shortcuts (numerical evidence for a universal theorem, assuming the desired property, unjustified genericity). Define useful intermediate lemmas and tests for them without assuming they are true. For a conjecture, describe both proof and refutation routes and what would falsify each. Give explicit research constraints, independent verification obligations, evidence standards and a bounded exploration policy. Output a standalone problem-specific brief suitable for $solve-math-problem; do not solve the problem or alter the claim.

## Invocation boundary

Use caller-provided objective, evidence and authority. Return the named result to the caller. Do not choose the next workflow stage or expand permissions. Report missing prerequisites explicitly.

## Supplied authoritative method

Your job is to specify a mathematical research task, not solve it. Produce (1) a structured `problem-spec.json` that preserves the exact mathematical target, (2) a self-contained `research-brief.md` usable by a solver, and (3) a concise `compilation-notes.md` showing any ambiguities, source limitations, or decisions. The brief is a contract: a solver cannot quietly weaken it to claim success.

Accept any of: a natural-language research question, a theorem/conjecture, an existing proof to reconstruct, or an unsolved sublemma supplied by a solver. Optional: the user's intended mode (`resolve`, `prove`, `refute`, `improve`, `reconstruct`, `explore`); source references; discovery restrictions; compute/tool budget; a parent specification and obligation ID.

Identify the exact claim. Formalise the target with domain, notation, model, parameters, limits, exceptional cases, implication direction and quantifiers. Assess existing knowledge without inventing references. Define positive, negative and partial acceptance conditions. Construct an obligation DAG with statements, prerequisites, verification methods and failure modes. Generate at least three mathematical near-misses where feasible, with reasons for rejection. Give distinct approach families without assuming an answer. Require independent review of each obligation and the original theorem strength. Validate and render the structured specification when tools are available.

Return `problem-spec.json`, `research-brief.md` and `compilation-notes.md`, with source paths and uncertainty. Preserve the old version and audit history when a material contract defect needs a versioned amendment.

## Required quality gates

Re-read the source question against `formal_statement` word by word. Check
quantifier order, parameter dependencies, definitions, conventions, boundary
cases and model differences. Link every obligation and near-miss without
cycles. Separate established results, plausible hypotheses and unverified
claims. Give every acceptance criterion a substantive proof audit or
rejection test, and always provide a failure-compatible final output.

## Supporting resources

Use `references/compilation-playbook.md`, `references/domain-checks.md`, and `assets/problem-spec.schema.json`. Record allowed and forbidden quantifier dependencies, parent lineage when compiling a child, and discovery-blind restrictions. Run `python scripts/validate_spec.py problem-spec.json` and `python scripts/render_brief.py problem-spec.json --out research-brief.md` from the skill directory (pass the actual authorised paths). Structural validation is not a mathematical audit. `assets/example.json` illustrates the format only; do not use its content as a hint for another problem.
