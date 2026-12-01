# Skill map

All skills are callable directly or by a generic graph. The specialised spec-convergence loop has six core skills. `.agents/workflow/workflow.toml` owns mechanical workflow policy, and `.agents/workflow/run.py` checks transitions and saves session state. Skills guide judgement inside those operations. Every other installed skill is an optional bounded tool. Optional skills do not create workflow phases or own future-work decisions.

## Core loop

- `$orchestrator`: Dispatch the project-scoped spec-convergence loop through the DSL runner.
- `$conformance`: Compare `.codex/ai_space/SPEC.md` with the repository and return material findings or `PASS`.
- `$outcome-decomposition`: Group current findings into independent durable workstreams.
- `$select-ready-work`: Select the next useful ready independent workstreams.
- `$plan`: Create one implementation-ready plan for one selected workstream.
- `$plan-review`: Independently accept, reject, or block one workstream plan.

## Planning and review tools

- `$change-impact-analysis`: Trace downstream effects of shared interface, schema, config, or behaviour changes.
- `$first-principles`: Challenge assumptions and reason from the underlying problem.
- `$parallel-safety`: Check accepted plans for safe parallel execution.
- `$peer-review`: Review repository defensibility and reproducibility.
- `$plan-desk-check`: Simulate one plan before implementation begins.
- `$plan-elegance`: Review whether a plan is the simplest coherent solution.
- `$plan-preflight`: Check mechanical plan completeness when useful or required by the workflow's preflight policy.
- `$plan-sub`: Break one accepted plan step into local execution substeps.
- `$plan-parallel-collate`: Collate parallel plan results into one reviewable plan state.
- `$strategy-review`: Reframe the current approach after repeated failure or no progress.
- `$procedural-task-entry-points`: Keep concrete task control flow procedural.

## Specification tools

- `$requirements-discovery`: Explore unclear requirements or repository evidence before conformance review or planning.
- `$finding-verification`: Independently verify one disputed or weakly evidenced conformance finding.
- `$verify-finding`: Verify one disputed, ambiguous, or weakly evidenced finding.
- `$spec-edit`: Apply an explicitly authorised minimal edit to `.codex/ai_space/SPEC.md`.

## Implementation and diagnostic tools

- `$bulk-read`: Summarise bounded large reads into cited evidence.
- `$pattern-write`: Apply one planned mechanical file change.
- `$code-tour`: Create a verified CodeTour walkthrough when requested.
- `$scientific-literature-review`: Produce a traceable literature review for a defined question.

- `$adversarial-review`: Challenge a non-trivial decision with a fresh-context critic.
- `$ask-first`: Clarify the request before planning or implementation when the user asks for that mode.
- `$bounded-execution`: Keep long or stateful agent work bounded, checked, and resumable.
- `$comprehensive-testing`: Design or review practical multi-layer test coverage.
- `$diagnose`: Find the underlying cause of a failure or unexplained behaviour.
- `$done`: Check completion and produce `[DONE]` or `[BLOCKED]` evidence.
- `$implementation-desk-check`: Trace implementation behaviour without running the target behaviour.
- `$simplified-technical-english`: Rewrite agent-facing English to reduce ambiguity.
- `$test-driven-development`: Drive behaviour changes with failing and passing tests.
- `$vertical-slicing`: Build multi-file work in small validated vertical slices.
- `$workflow-ontology`: Classify repository work by project workflow type.
- `$workflow-structure`: Define the minimal resumable `.codex/ai_space` session layout.

## Maintenance, learning, session, and style tools

- `$learn`: Record durable lessons and unresolved follow-up work.
- `$retro`: Review process quality, progress rate, efficiency, and orchestration behaviour.
- `$progress-report`: Write a quantitative report for one orchestration session.
- `$maintain-declutter`: Audit repository files for commit, archive, move, or human-review decisions.
- `$thorough-removal`: Remove obsolete repository paths and their orphaned consequences.
- `$maintain-despaghettify`: Review tangled structure, coupling, and dependency spread.
- `$maintain-elegance`: Review repository-wide simplicity, coherence, and capability fit.
- `$maintain-review`: Review drift away from the spec and core capabilities.
- `$maintain-techdebt`: Review technical debt and future maintenance cost.
- `$parsimonious`: Review caller-scoped work for unnecessary cost and unjustified complexity.
- `$find-dev-artifacts`: Find development-process names that obscure stable capabilities.
- `$maintain-terminology`: Check resources for accepted project terminology and prohibited ideas.
- `$session-clean`: Consolidate session clutter without deleting durable evidence.
- `$session-compact`: Compact session state while preserving resumability.
- `$session-end`: Write a reproducible end-of-session handover.
- `$session-start`: Start a minimal resumable orchestration session.
- `$code-style`: Apply the repository coding style.
- `$henrys-voice`: Draft free text in Henry Atkins's analytical technical voice.
- `$technical-writing`: Write clear technical prose for a defined reader and task.
- `$writing-guide`: Apply the repository writing guide to agent-facing and human-facing text.
- `$write-concisely`: Tighten prose without dropping evidence or conditions.
- `$unslop`: Remove machine-written filler and decorative language.
- `$verbosity-review`: Review response length and information density.

## Explanation and evidence tools

- `$why`: Explain repository decisions from local implementation and evidence.
- `$teach`: Explain a repository feature, change, or flow without editing it.
- `$show-me-your-work`: Keep a compact decision trail for long or unattended work.
- `$glossary`: Resolve repository workflow, agent, and skill terms using accepted vocabulary.

The action glossary and work-type rules remain in `AGENTS.md`.
The source `SKILL (8).md` is therefore subsumed and is not installed as a duplicate skill.

## Discovery

If skill invocation is unavailable, locate the matching `SKILL.md` recursively under `.agents/skills/` using its frontmatter `name`.

## Generic workflows

Use `python initai.py registry` for the current skill, stage and agent catalogue. `$design-workflow` assembles reusable graphs; `$run-workflow` dispatches them.
