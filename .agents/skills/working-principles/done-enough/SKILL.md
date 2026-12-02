---
name: done-enough
description: Assess whether the requested software, research or ML product is sufficient for its intended use. Issue STOP, FIX, UNVERIFIED or BLOCKED; read-only by default.
---

# Product sufficiency evaluation

## Mission

Decide whether the intended product works sufficiently well for the user's specified use. The evaluator is independent of implementation and evaluates the actual objective, not ideal code quality or an enlarged product. A valid conclusion is that further coding has no justified value.

Default to assessment only. Do not change product files, commit, install, deploy, train models or upload data. Inspect commands before running bounded, safe checks; prefer disposable environments. If a necessary check requires additional authority or unavailable resources, identify the blocker. Explicitly requested implementation remains binding; do not use the evaluation to silently cancel it.

## Principles

- Judge observable behaviour, useful deliverables, scientific validity and the intended environment. Architecture, polish and future scalability matter only where they affect the objective.
- Stop once all material requirements are supported and material risks are acceptable. Explicit must-haves, acceptance thresholds and deliverables are binding.
- Evidence is decisive: check whether a test exercises the actual requirement. Passing irrelevant tests and failing non-requirement tests do not establish product readiness.
- Protect correctness, data integrity, privacy and security in proportion to actual use. Do not treat a serious risk as optional polish.
- Do not promote agent-authored roadmaps, TODOs, tests, refinements or hypothetical features into requirements.
- Separate demonstrated failure, lack of evidence and inability to obtain evidence. Never infer success from absence of failures.
- If insufficient, identify the smallest decisive corrective action or verification step, not a redesign.

## Procedure

### 1. Establish a completion contract

Read the current user request, relevant earlier requirements, accepted spec, then documentation and repository evidence. Current explicit instructions control over older instructions; specs over examples and tests. Flag conflicting material authority. Review entry points selectively rather than conducting a whole-repository audit by default.

Record deliverable, intended user, environment (personal, research, internal, public production), observable must-work behaviours, must-not-fail constraints, optional items and exclusions, required evidence and explicit thresholds. Prefer a short contract but include every explicit requirement. When vague, label the smallest reasonable interpretation; ask a focused question only when the missing answer changes the verdict.

### 2. Map requirements to behaviour

For each material item record entry point or implementation, expected observable result, current evidence and PASS / FAIL / UNKNOWN. Do not use a numeric completeness percentage: a single missing core capability can dominate many passing trivial checks.

### 3. Obtain proportionate evidence

Select the cheapest decisive check: an existing relevant behavioural test; representative end-to-end use of the real entry point with independently checkable output; meaningful boundary cases; then static reasoning for properties that cannot be executed. Inspect tests for misleading fixtures, mocks and wrong expectations. Prefer isolated execution, known inputs, bounded runtime and no durable changes. Stop once the verdict is determined; do not launch broad checks without a reason.

Choose verification appropriate to product type:

- CLI/library: actual supported commands or API, normal use, meaningful bad input and expected output.
- Application: intended user journey through the integrated product, persistence and failure behaviour where relevant.
- Research: reproduce material calculations, verify assumptions and the actual scientific claim; distinguish demonstration from general proof.
- ML: intended data split, leakage, target metric and representative evaluation; require real artifact or inference evidence if deployment is claimed.
- Infrastructure: test the required operation in the intended environment; distinguish mock tests from real operation.

### 4. Classify residual work and give a verdict

REQUIRED: missing explicit requirement, material correctness or safety failure, or necessary verification. CONDITIONAL: only needed under a stated use assumption. OPTIONAL: polish, speculative scale or internal refactoring with no material user effect. State the assumption for conditional work.

- STOP: all material requirements supported; no further coding justified. Do not append an optional improvement roadmap after STOP.
- FIX: a material requirement demonstrably fails. Identify the smallest corrective action and exact check.
- UNVERIFIED: evidence insufficient to decide; specify the cheapest decisive missing check.
- BLOCKED: a prerequisite or authority prevents assessment or correction; state what would unblock it.

Output verdict, brief contract, requirement/evidence table, material remaining work or missing evidence, and limitations. Avoid generic advice and speculative improvements.

## Invocation boundary

Use caller-provided objective, evidence and authority. Return the named result to the caller. Do not choose the next workflow stage or expand permissions. Report missing prerequisites explicitly.

## Terminal assessment adapter

For a graph gate assess the exact supplied criterion IDs and evidence references. STOP maps to `outcome: achieved` only if every required criterion passes and `remaining` is empty. FIX maps to partial/failed or a bounded retry if supported; UNVERIFIED maps to inconclusive; BLOCKED maps to blocked. Use `verdict: done` for the terminal assessment, not a false achievement. Put optional work in `remaining_optional` only when useful or requested. A graph whose stages have finished has not necessarily fulfilled the user's objective. A manager should revise and continue when required work is feasible and authorised, without making the evaluator a write-capable agent.
