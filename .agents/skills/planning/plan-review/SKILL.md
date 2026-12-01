---
name: plan-review
description: Independently review one workstream plan for spec alignment, completeness, scope, validation and implementation clarity. Return ACCEPT, REJECT or BLOCKED.
---

## Invocation boundary

For a generic call, review the supplied plan against its objective, authority, scope and verification. Return ACCEPT, REJECT or BLOCKED with evidence for each material criterion, including elegance and alternatives. Apply the exact table, manifest and DSL handoff below only when the caller selects the full spec-convergence contract. Do not start replanning.

# [PLAN.REVIEW]

Review one plan against its workstream findings, `.codex/ai_space/SPEC.md`, and the relevant repository state.

Return exactly one verdict:

- `ACCEPT`;
- `REJECT`;
- `BLOCKED`.

Accept only when the plan:

- addresses the source findings and spec authority;
- has one coherent outcome;
- has a clear bounded write scope;
- gives an implementation agent enough detail to work without product invention;
- includes meaningful validation;
- protects important invariants;
- avoids legacy compatibility, band-aids, silent fallback and unrelated work;
- answers `Am I going in Circles?`;
- answers `Is there a more elegant way of doing this?`
- contains the complete assigned finding records verbatim, or exactly `Findings: none`;
- contains substantive Solutions.1.a-d and Solutions.2.a-d evidence;
- records independent `$code-style`, `$maintain-review`, `$maintain-elegance`, `$parsimonious`, `$adversarial-review`, and `$plan-desk-check` results;
- contains explicit evidence sections for code style, `AGENTS.md`, parsimony, elegance, finding resolution, bugs, software-BS, code bloat, specification alignment, adversarial evaluation, and independent desk-check;
- ends with an `In-Plan Review Evidence Table` Y/N table whose every row is `Y`;
- uses exactly `No` or `Yes, <specific explanation and examples>` for the elegance section, with `Yes, ...` requiring replanning rather than acceptance.

- preflight status under `.agents/workflow/workflow.toml` and unresolved mechanical defects;
- source finding and spec traceability;
- one coherent workstream outcome;
- correct Primary Work Type;
- capability-first alignment with assigned findings;
- top-down convergence impact;
- minimal complete implementation;
- coherent end state rather than minimum-diff optimisation;
- recursive orphan cleanup where the accepted scope permits it;
- phase boundaries that leave a clear, testable state;
- exact write/off-limits scope;
- dependencies and parallel-safety;
- contracts changed/consumed;
- protected invariants and prohibited behaviour;
- implementation-order logic;
- behavioural validation strength;
- clear validation commands and evidence paths; assess command manifests when the accepted scope requires them;
- completeness of the DSL planning handoff and required evidence; assess extra ledgers only when the plan requires them;
- overengineering, technical debt and repository fit;
- whether `Am I going in Circles?` honestly identifies repeated or reactive work;
- whether `Is there a more elegant way of doing this?` considers a simpler complete repository-fitting route.

Use retained supporting lenses when relevant:

- `plan-elegance`;
- `maintain-review`;
- `maintain-elegance`;
- `maintain-techdebt`;
- `maintain-despaghettify`;
- `maintain-declutter`;
- `peer-review`.

They inform this single plan-review verdict; they do not create additional workflow phases.

A rejection returns concrete findings about the plan. Do not write the replacement plan inside the review.

Use `$plan-preflight`, `$change-impact-analysis`, `$plan-elegance`, `$peer-review`, or maintenance skills as optional review lenses when their question matters. They do not add stages to the orchestrator loop.

For this contract, the named quality skills are required review lenses. Run them independently from the planner and report only exceptions. Reject missing explicit review sections, missing evidence, missing rows, duplicate rows, `N` values, malformed or contradictory elegance text, incomplete finding copies, or a summary table that is not the final plan section. The summary table is evidence of the sections, not a substitute for them.

For DSL sessions, review the current `plan_id` and the saved plan text provided by the task. Return the `plan_review` JSON contract in `.agents/workflow/results.schema.json`, with a written evidence file, through the orchestrator. The reviewer must be a different actual agent instance from the planner. Never approve an edited plan under its old ID; return it to planning.

Preflight policy is defined once in `.agents/workflow/workflow.toml`. With `preflight = "optional"`, `SKIPPED` is allowed and is not a rejection reason. With `preflight = "required"`, only `PASS` is allowed. Known mechanical defects still require correction in either case. A command manifest, evidence ledger, baseline snapshot or requirement registry is not a default DSL prerequisite.


## Capability-first gate

Reject support-only churn unless it directly unlocks the assigned capability or evidence required by the workstream. Planning may include workflow, validation or local infrastructure only when it is the shortest complete route to resolving the source findings.

## Reject when

- required preflight has not passed, or known mechanical defects remain;
- the workstream/finding/spec traceability is absent or incorrect;
- the plan does not fully remove the assigned misalignment;
- it broadens into unrelated work or fragments one coherent result unnecessarily;
- it starts with support software without showing that it is the shortest route to required behaviour;
- support-only work claims capability progress or displaces open capability findings;
- exact file scope, dependencies, contract effects or owner are missing;
- it conflicts with another active workstream;
- validation is vague, toy-only or does not prove the assigned behaviour;
- required validation/result evidence is incomplete, or a command manifest or ledger explicitly required by the plan is incomplete;
- temporary/workaround/fluff output may survive;
- capability progress is claimed for support-only work;
- the plan preserves orphaned paths without evidence or authority;
- the plan uses a progress appendix instead of session progress artefacts;
- a simpler repository-fitting solution is clearly available and unaddressed;
- it relies on an assumed later repair pass;
- There is a more elegant way of doing it;
- either required reflection section is missing, superficial or contradicted by the plan.

`BLOCKED` is only for missing authority, tooling, data or a safe execution path, not ordinary plan defects.
