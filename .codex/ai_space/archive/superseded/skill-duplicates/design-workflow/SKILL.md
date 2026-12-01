---
name: design-workflow
description: Select, adapt, compose or create the smallest adequate workflow for an objective using available stages, skills and agents.
---

# Objective

Return a mechanically valid, parameterised workflow design and concise rationale, not the implementation of the user's task. This skill is independently callable; the caller owns execution and may choose not to use the runner.

# Inputs

Objective, relevant project context, acceptance criteria, risk, available execution capabilities and permissions. If operating in InitAI, discover actual capabilities via `python initai.py registry` and `python initai.py workflow list`. Read relevant skill and persona definitions, not the entire catalogue.

# Procedure

1. Define the requested outcome and minimum evidence needed. Distinguish requirements from optional improvements. A trivial task can be handled directly; do not impose a graph on it.
2. Search the standard, project and discovered libraries. Prefer REUSE when a workflow fits; ADAPT or COMPOSE when useful; CREATE when no suitable process exists. Unreviewed discovered templates need inspection before reuse. Read the actual workflow and check assumptions, not only its name. For spec-convergence use the established `.agents/workflow/` runner via `$orchestrator`, not a weaker general graph.
3. Break the task into independently verifiable operations. Use general stages as contracts; choose the actual skills for each stage, including complementary skills where useful. Choose a specific agent or `self` based on capabilities, risk and context. A skill need not be used only with its namesake stage. Distinguish local work from native delegated work. If delegation is unavailable, explicitly recompile a suitable local graph; do not claim independent review when independence is required.
4. Compare plausible sequences or parallel structures proportional to task complexity. Add dependencies for actual data and resource needs. Bind every required input to `$input.<name>` or `<ancestor>.<output>`. Use distinct stage nodes for independent agent executions. Allocate narrow repository-relative read/write scopes. Write stages need explicit narrow authorised scopes (use `$write_scope` for reusable templates); do not pretend overlapping stages are safe to parallelise.
5. Specify a final gate and concrete acceptance evidence. Represent retries as bounded repetition, not cycles. Do not silently broaden the goal. For independent review use distinct worker identities and the appropriate persona. A failed review must not be submitted as a successful acceptance gate.
6. Parameterise task-specific values. Store them in run inputs, not workflow definitions. Do not embed secrets or project-specific paths in reusable candidates. Standard templates are never overwritten; adaptations get their own identities. `workflow retain` creates a review-required local candidate; curate before promoting it to `workflows/project/`.
7. Validate the graph with `python initai.py workflow validate <file>`. Fix structural errors. Check semantic skill fit and acceptance coverage yourself: validation cannot prove either. Render it using `workflow visualise`. Explain the selected workflow, material stage dependencies, skill/agent choices, parallelism, completion and stopping policy. Provide the diagram for nontrivial tasks.

# Output

Selection decision; reusable workflow TOML or JSON (or existing ID); separate task inputs; concise rationale; validation result; required evidence and any limitations. Return control to the caller. Only create files within the authorised scope. Do not execute the graph or mutate the library unless requested by the caller.
