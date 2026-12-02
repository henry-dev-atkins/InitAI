---
name: design-workflow
description: Select, adapt, compose or create the smallest adequate workflow for an objective using available stages, skills and agents.
---

# Objective

Return a mechanically valid, parameterised workflow design and concise rationale, not the implementation of the user's task. This skill is independently callable; the caller owns execution and may choose not to use the runner.

# Inputs

Objective, relevant project context, acceptance criteria, risk, available execution capabilities and permissions. If operating in InitAI, discover actual capabilities via `python initai.py registry` and `python initai.py workflow list`. Read relevant skill and persona definitions, not the entire catalogue.

## Findings-led delivery pattern

For a project-wide or conformance request, use the ordered loop:

`inspect → record findings → normalise and deduplicate → group into workstreams → plan → implement → validate → update statuses`

Maintain one stable findings table. Include, as applicable: ID, category,
description, requirement, evidence, location, desired state, present state,
status, impact, workstream, validation test and evidence status. Preserve
finding identities and source evidence while deduplicating. Mark `FIXED` only
with direct code/test or equivalent artefact evidence. Keep unavailable
hardware, access and deployment checks separate as deferred external gates.

# Procedure

1. Define the requested outcome and minimum evidence needed. Distinguish requirements from optional improvements. A trivial task can be handled directly; do not impose a graph on it.
2. Search the standard, project and discovered libraries. Prefer REUSE when a workflow fits; ADAPT or COMPOSE when useful; CREATE when no suitable process exists. Unreviewed discovered templates need inspection before reuse. Read the actual workflow and check assumptions, not only its name. For spec-convergence use the standard generic `spec-convergence` graph and `$orchestrator` method, retaining fresh full conformance. Revise the pending DAG when new evidence changes the approach.
3. Break the task into independently verifiable operations. Use general stages as contracts; choose the actual skills for each stage, including complementary skills where useful. Choose a specific agent or `self` based on capabilities, risk and context. A skill need not be used only with its namesake stage. Distinguish local work from native delegated work. If delegation is unavailable, explicitly recompile a suitable local graph; do not claim independent review when independence is required.
4. Compare plausible sequences or parallel structures proportional to task complexity. Add dependencies for actual data and resource needs. Bind every required input to `$input.<name>` or `<ancestor>.<output>`. Use distinct stage nodes for independent agent executions. Allocate narrow repository-relative read/write scopes. Write stages need explicit narrow authorised scopes (use `$write_scope` for reusable templates); do not pretend overlapping stages are safe to parallelise.
5. Specify stage-specific artifact contracts and a final gate with concrete acceptance evidence. For uncertain outcomes design conditional branches, explicitly optional join inputs, and bounded targeted recovery. For findings lists plan a drained expansion before the final gate rather than guessing the number of work items. Represent retries as bounded repetition, not cycles. Do not silently broaden the goal. For independent review use distinct worker identities and the appropriate persona. A failed review must not be submitted as a successful acceptance gate.
   Require a one-sentence reason for every delegated stage and every non-trivial parallel group. Choose local execution when delegation would duplicate investigation or add no material value.
6. Parameterise task-specific values. Store them in run inputs, not workflow definitions. Do not embed secrets or project-specific paths in reusable candidates. Standard templates are never overwritten; adaptations get their own identities. `workflow retain` creates a review-required local candidate; curate before promoting it to `workflows/project/`.
7. Validate the graph with `python initai.py workflow validate <file>`. Fix structural errors. Check semantic skill fit and acceptance coverage yourself: validation cannot prove either. Render it using `workflow visualise`. Explain the selected workflow, material stage dependencies, skill/agent choices, parallelism, completion and stopping policy. Provide the diagram for nontrivial tasks.

# Output

Selection decision; reusable workflow TOML or JSON (or existing ID); separate task inputs; concise rationale; validation result; required evidence and any limitations. Return control to the caller. Only create files within the authorised scope. Do not execute the graph or mutate the library unless requested by the caller.

## Composition desk check
Compare direct execution, a matching library template, and a task-specific graph on uncertainty reduced, expected rework, review independence, actual resource contention and context overhead. Choose the least costly design that covers all acceptance criteria. For each node write one sentence explaining the failure or uncertainty it addresses; remove a node that has no distinct contribution. Mark a primary method, supporting methods, and review lenses explicitly when they differ. Bind prerequisites to concrete artifacts. Use `workflow conflicts` with the proposed inputs; a parallel-looking graph with overlapping write reservations is not a parallel plan.

When executing the `workflow-definition` stage, return `definition` (the full parsed workflow object), `rationale` and `alternatives`. The runner compiles the definition on submission. A valid diagram is not a substitute for a compilable graph. The catalogue reports historical achieved and other terminal outcomes; use these as evidence, not as a guarantee that a template fits. Mark a node objective `reusable_objective = true` only when it is general procedural wording, with no task-specific data.

Use `procedure` for reusable node methodology and `$input` bindings for task-specific values. Retention marks a candidate with omitted unclassified literal objectives; it cannot start until reviewed and corrected. Bind required executable checks to named downstream test/validation nodes. Conditional outcome names must be declared by their stage. For specification-edit preflight pass `--spec-edit-authorised` only when the user has actually granted that authority.

## Scope and ambition

When the user explicitly invites broader exploration, consider changing the level of the objective, increasing depth of investigation, and exploring alternative solution families. Present material changes in scope for approval before implementing them. A small explicit objective stays small. Evaluate generated output by its usefulness to the human, the evidence behind it and the effort needed to understand it. Do not increase volume or add process for its own sake.
