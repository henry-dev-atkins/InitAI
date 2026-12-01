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


## Complete skill catalogue

Generated from installed skill frontmatter. Invocation names do not depend on folder placement.

- `$learn` — [learning/learn](learning/learn/SKILL.md)
- `$propose-learning` — [learning/propose-learning](learning/propose-learning/SKILL.md)
- `$retro` — [learning/retro](learning/retro/SKILL.md)
- `$find-dev-artifacts` — [maintain/find-dev-artifacts](maintain/find-dev-artifacts/SKILL.md)
- `$maintain-declutter` — [maintain/maintain-declutter](maintain/maintain-declutter/SKILL.md)
- `$maintain-despaghettify` — [maintain/maintain-despaghettify](maintain/maintain-despaghettify/SKILL.md)
- `$maintain-elegance` — [maintain/maintain-elegance](maintain/maintain-elegance/SKILL.md)
- `$maintain-review` — [maintain/maintain-review](maintain/maintain-review/SKILL.md)
- `$maintain-techdebt` — [maintain/maintain-techdebt](maintain/maintain-techdebt/SKILL.md)
- `$maintain-terminology` — [maintain/maintain-terminology](maintain/maintain-terminology/SKILL.md)
- `$optimise-context` — [maintain/optimise-context](maintain/optimise-context/SKILL.md)
- `$parsimonious` — [maintain/parsimonious](maintain/parsimonious/SKILL.md)
- `$thorough-removal` — [maintain/thorough-removal](maintain/thorough-removal/SKILL.md)
- `$design-math-problem` — [maths/design-math-problem](maths/design-math-problem/SKILL.md)
- `$mathematical-experiment` — [maths/mathematical-experiment](maths/mathematical-experiment/SKILL.md)
- `$proof-strategy` — [maths/proof-strategy](maths/proof-strategy/SKILL.md)
- `$solve-math-problem` — [maths/solve-math-problem](maths/solve-math-problem/SKILL.md)
- `$verify-math` — [maths/verify-math](maths/verify-math/SKILL.md)
- `$orchestrator` — [orchestrator](orchestrator/SKILL.md)
- `$assess-plan` — [planning/assess-plan](planning/assess-plan/SKILL.md)
- `$change-impact-analysis` — [planning/change-impact-analysis](planning/change-impact-analysis/SKILL.md)
- `$decompose` — [planning/decompose](planning/decompose/SKILL.md)
- `$define-goal` — [planning/define-goal](planning/define-goal/SKILL.md)
- `$design` — [planning/design](planning/design/SKILL.md)
- `$first-principles` — [planning/first-principles](planning/first-principles/SKILL.md)
- `$outcome-decomposition` — [planning/outcome-decomposition](planning/outcome-decomposition/SKILL.md)
- `$parallel-safety` — [planning/parallel-safety](planning/parallel-safety/SKILL.md)
- `$peer-review` — [planning/peer-review](planning/peer-review/SKILL.md)
- `$plan` — [planning/plan](planning/plan/SKILL.md)
- `$plan-desk-check` — [planning/plan-desk-check](planning/plan-desk-check/SKILL.md)
- `$plan-elegance` — [planning/plan-elegance](planning/plan-elegance/SKILL.md)
- `$plan-parallel-collate` — [planning/plan-parallel-collate](planning/plan-parallel-collate/SKILL.md)
- `$plan-preflight` — [planning/plan-preflight](planning/plan-preflight/SKILL.md)
- `$plan-review` — [planning/plan-review](planning/plan-review/SKILL.md)
- `$plan-sub` — [planning/plan-sub](planning/plan-sub/SKILL.md)
- `$select-ready-work` — [planning/select-ready-work](planning/select-ready-work/SKILL.md)
- `$strategy-review` — [planning/strategy-review](planning/strategy-review/SKILL.md)
- `$why` — [planning/why](planning/why/SKILL.md)
- `$assumption-audit` — [reasoning/assumption-audit](reasoning/assumption-audit/SKILL.md)
- `$brainstorm` — [reasoning/brainstorm](reasoning/brainstorm/SKILL.md)
- `$outside-the-box` — [reasoning/outside-the-box](reasoning/outside-the-box/SKILL.md)
- `$synthesise` — [reasoning/synthesise](reasoning/synthesise/SKILL.md)
- `$analyse-results` — [research/analyse-results](research/analyse-results/SKILL.md)
- `$benchmark` — [research/benchmark](research/benchmark/SKILL.md)
- `$experiment-design` — [research/experiment-design](research/experiment-design/SKILL.md)
- `$research` — [research/research](research/research/SKILL.md)
- `$run-experiment` — [research/run-experiment](research/run-experiment/SKILL.md)
- `$progress-report` — [session/progress-report](session/progress-report/SKILL.md)
- `$session-clean` — [session/session-clean](session/session-clean/SKILL.md)
- `$session-compact` — [session/session-compact](session/session-compact/SKILL.md)
- `$session-end` — [session/session-end](session/session-end/SKILL.md)
- `$session-start` — [session/session-start](session/session-start/SKILL.md)
- `$conformance` — [spec/conformance](spec/conformance/SKILL.md)
- `$finding-verification` — [spec/finding-verification](spec/finding-verification/SKILL.md)
- `$requirements-discovery` — [spec/requirements-discovery](spec/requirements-discovery/SKILL.md)
- `$spec-edit` — [spec/spec-edit](spec/spec-edit/SKILL.md)
- `$verify-finding` — [spec/verify-finding](spec/verify-finding/SKILL.md)
- `$write-specification` — [spec/write-specification](spec/write-specification/SKILL.md)
- `$code-style` — [style/code-style](style/code-style/SKILL.md)
- `$henrys-voice` — [style/henrys-voice](style/henrys-voice/SKILL.md)
- `$technical-writing` — [style/technical-writing](style/technical-writing/SKILL.md)
- `$unslop` — [style/unslop](style/unslop/SKILL.md)
- `$writing-guide` — [style/writing-guide](style/writing-guide/SKILL.md)
- `$conclude` — [validation/conclude](validation/conclude/SKILL.md)
- `$done-enough` — [validation/done-enough](validation/done-enough/SKILL.md)
- `$test` — [validation/test](validation/test/SKILL.md)
- `$validate` — [validation/validate](validation/validate/SKILL.md)
- `$design-rsi-loop` — [workflows/design-rsi-loop](workflows/design-rsi-loop/SKILL.md)
- `$design-workflow` — [workflows/design-workflow](workflows/design-workflow/SKILL.md)
- `$evaluate-workflow` — [workflows/evaluate-workflow](workflows/evaluate-workflow/SKILL.md)
- `$run-workflow` — [workflows/run-workflow](workflows/run-workflow/SKILL.md)
- `$workflow-explain` — [workflows/workflow-explain](workflows/workflow-explain/SKILL.md)
- `$adversarial-review` — [working/adversarial-review](working/adversarial-review/SKILL.md)
- `$ask-first` — [working/ask-first](working/ask-first/SKILL.md)
- `$bounded-execution` — [working/bounded-execution](working/bounded-execution/SKILL.md)
- `$bulk-read` — [working/bulk-read](working/bulk-read/SKILL.md)
- `$code-tour` — [working/code-tour](working/code-tour/SKILL.md)
- `$comprehensive-testing` — [working/comprehensive-testing](working/comprehensive-testing/SKILL.md)
- `$diagnose` — [working/diagnose](working/diagnose/SKILL.md)
- `$done` — [working/done](working/done/SKILL.md)
- `$glossary` — [working/glossary](working/glossary/SKILL.md)
- `$implement` — [working/implement](working/implement/SKILL.md)
- `$implementation-desk-check` — [working/implementation-desk-check](working/implementation-desk-check/SKILL.md)
- `$inspect-repo` — [working/inspect-repo](working/inspect-repo/SKILL.md)
- `$integrate` — [working/integrate](working/integrate/SKILL.md)
- `$pattern-write` — [working/pattern-write](working/pattern-write/SKILL.md)
- `$procedural-task-entry-points` — [working/procedural-task-entry-points](working/procedural-task-entry-points/SKILL.md)
- `$reproduce` — [working/reproduce](working/reproduce/SKILL.md)
- `$scientific-literature-review` — [working/scientific-literature-review](working/scientific-literature-review/SKILL.md)
- `$show-me-your-work` — [working/show-me-your-work](working/show-me-your-work/SKILL.md)
- `$simplified-technical-english` — [working/simplified-technical-english](working/simplified-technical-english/SKILL.md)
- `$teach` — [working/teach](working/teach/SKILL.md)
- `$test-driven-development` — [working/test-driven-development](working/test-driven-development/SKILL.md)
- `$verbosity-review` — [working/verbosity-review](working/verbosity-review/SKILL.md)
- `$vertical-slicing` — [working/vertical-slicing](working/vertical-slicing/SKILL.md)
- `$workflow-ontology` — [working/workflow-ontology](working/workflow-ontology/SKILL.md)
- `$workflow-structure` — [working/workflow-structure](working/workflow-structure/SKILL.md)
- `$write-concisely` — [working/write-concisely](working/write-concisely/SKILL.md)
