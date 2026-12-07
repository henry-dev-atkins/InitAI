# Skill map

All skills are callable directly or by a generic graph. The spec-convergence graph uses the same generic scheduler as other workflows. Skills guide judgement inside those operations. Every other installed skill is an optional bounded tool. Optional skills do not create workflow phases or own future-work decisions.

## Core loop

- `$orchestrator`: Dispatch the project-scoped spec-convergence loop through the DSL runner.
- `$conformance`: Compare `.codex/ai_space/SPEC.md` with the repository and return material findings or `PASS`.
- `$outcome-decomposition`: Group current findings into independent durable workstreams.
- `$select-ready-work`: Select the next useful ready independent workstreams.
- `$plan`: Create one implementation-ready plan for one selected workstream.
- `$solve-problem`: Turn a defined problem into a reasoned solution before implementation planning.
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
- `$maintain-declutter`: Audit repository files for commit, pending human disposal, move, or human-review decisions.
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

- `$learn` — [agentic-workflows/learn/learn](agentic-workflows/learn/learn/SKILL.md)
- `$propose-learning` — [agentic-workflows/learn/propose-learning](agentic-workflows/learn/propose-learning/SKILL.md)
- `$retro` — [agentic-workflows/learn/retro](agentic-workflows/learn/retro/SKILL.md)
- `$find-dev-artifacts` — [maintain/removal/find-dev-artifacts](maintain/removal/find-dev-artifacts/SKILL.md)
- `$maintain-declutter` — [maintain/structure/maintain-declutter](maintain/structure/maintain-declutter/SKILL.md)
- `$maintain-despaghettify` — [maintain/structure/maintain-despaghettify](maintain/structure/maintain-despaghettify/SKILL.md)
- `$maintain-elegance` — [maintain/structure/maintain-elegance](maintain/structure/maintain-elegance/SKILL.md)
- `$maintain-review` — [maintain/correctness/maintain-review](maintain/correctness/maintain-review/SKILL.md)
- `$maintain-techdebt` — [maintain/correctness/maintain-techdebt](maintain/correctness/maintain-techdebt/SKILL.md)
- `$maintain-terminology` — [maintain/language/maintain-terminology](maintain/language/maintain-terminology/SKILL.md)
- `$optimise-context` — [agentic-workflows/manage/optimise-context](agentic-workflows/manage/optimise-context/SKILL.md)
- `$parsimonious` — [working-principles/parsimonious](working-principles/parsimonious/SKILL.md)
- `$thorough-removal` — [maintain/removal/thorough-removal](maintain/removal/thorough-removal/SKILL.md)
- `$design-math-problem` — [science/maths/design-math-problem](science/maths/design-math-problem/SKILL.md)
- `$creative-literature-review` — [science/creative-literature-review](science/creative-literature-review/SKILL.md)
- `$mathematical-experiment` — [science/maths/mathematical-experiment](science/maths/mathematical-experiment/SKILL.md)
- `$proof-strategy` — [science/maths/proof-strategy](science/maths/proof-strategy/SKILL.md)
- `$solve-math-problem` — [science/maths/solve-math-problem](science/maths/solve-math-problem/SKILL.md)
- `$verify-math` — [science/maths/verify-math](science/maths/verify-math/SKILL.md)
- `$orchestrator` — [agentic-workflows/compose/orchestrator](agentic-workflows/compose/orchestrator/SKILL.md)
- `$assess-plan` — [planning/check/assess-plan](planning/check/assess-plan/SKILL.md)
- `$change-impact-analysis` — [planning/assess-impact/change-impact-analysis](planning/assess-impact/change-impact-analysis/SKILL.md)
- `$decompose` — [planning/shape/decompose](planning/shape/decompose/SKILL.md)
- `$define-goal` — [human-prompts/define-the-problem/define-goal](human-prompts/define-the-problem/define-goal/SKILL.md)
- `$design-feature` — [human-prompts/add-a-harness-feature](human-prompts/add-a-harness-feature/SKILL.md)
- `$design` — [planning/shape/design](planning/shape/design/SKILL.md)
- `$first-principles` — [working-principles/first-principles](working-principles/first-principles/SKILL.md)
- `$outcome-decomposition` — [planning/shape/outcome-decomposition](planning/shape/outcome-decomposition/SKILL.md)
- `$parallel-safety` — [planning/assess-impact/parallel-safety](planning/assess-impact/parallel-safety/SKILL.md)
- `$peer-review` — [planning/check/peer-review](planning/check/peer-review/SKILL.md)
- `$plan` — [planning/plan](planning/plan/SKILL.md)
- `$solve-problem` — [finding-solutions/solve-problem](finding-solutions/solve-problem/SKILL.md)
- `$plan-desk-check` — [planning/check/plan-desk-check](planning/check/plan-desk-check/SKILL.md)
- `$plan-elegance` — [planning/plan-elegance](planning/plan-elegance/SKILL.md)
- `$plan-parallel-collate` — [planning/assess-impact/plan-parallel-collate](planning/assess-impact/plan-parallel-collate/SKILL.md)
- `$plan-preflight` — [planning/check/plan-preflight](planning/check/plan-preflight/SKILL.md)
- `$plan-review` — [planning/check/plan-review](planning/check/plan-review/SKILL.md)
- `$plan-sub` — [planning/check/plan-sub](planning/check/plan-sub/SKILL.md)
- `$select-ready-work` — [planning/select/select-ready-work](planning/select/select-ready-work/SKILL.md)
- `$strategy-review` — [finding-solutions/think/recover-direction/strategy-review](finding-solutions/think/recover-direction/strategy-review/SKILL.md)
- `$why` — [human-prompts/why](human-prompts/why/SKILL.md)
- `$assumption-audit` — [working-principles/assumption-audit](working-principles/assumption-audit/SKILL.md)
- `$brainstorm` — [finding-solutions/think/compare/brainstorm](finding-solutions/think/compare/brainstorm/SKILL.md)
- `$outside-the-box` — [finding-solutions/think/challenge/outside-the-box](finding-solutions/think/challenge/outside-the-box/SKILL.md)
- `$synthesise` — [finding-solutions/think/compare/synthesise](finding-solutions/think/compare/synthesise/SKILL.md)
- `$analyse-results` — [finding-solutions/test-hypotheses/analyse-results](finding-solutions/test-hypotheses/analyse-results/SKILL.md)
- `$benchmark` — [finding-solutions/test-hypotheses/benchmark](finding-solutions/test-hypotheses/benchmark/SKILL.md)
- `$experiment-design` — [finding-solutions/test-hypotheses/experiment-design](finding-solutions/test-hypotheses/experiment-design/SKILL.md)
- `$research` — [finding-solutions/test-hypotheses/research](finding-solutions/test-hypotheses/research/SKILL.md)
- `$browser-research` — [finding-solutions/test-hypotheses/browser-research](finding-solutions/test-hypotheses/browser-research/SKILL.md)
- `$run-experiment` — [finding-solutions/test-hypotheses/run-experiment](finding-solutions/test-hypotheses/run-experiment/SKILL.md)
- `$progress-report` — [agentic-workflows/manage/sessions/progress-report](agentic-workflows/manage/sessions/progress-report/SKILL.md)
- `$session-clean` — [agentic-workflows/manage/sessions/session-clean](agentic-workflows/manage/sessions/session-clean/SKILL.md)
- `$session-compact` — [agentic-workflows/manage/sessions/session-compact](agentic-workflows/manage/sessions/session-compact/SKILL.md)
- `$session-end` — [agentic-workflows/manage/sessions/session-end](agentic-workflows/manage/sessions/session-end/SKILL.md)
- `$session-start` — [agentic-workflows/manage/sessions/session-start](agentic-workflows/manage/sessions/session-start/SKILL.md)
- `$conformance` — [specification/conformance](specification/conformance/SKILL.md)
- `$finding-verification` — [specification/finding-verification](specification/finding-verification/SKILL.md)
- `$requirements-discovery` — [human-prompts/define-the-problem/requirements-discovery](human-prompts/define-the-problem/requirements-discovery/SKILL.md)
- `$spec-edit` — [specification/spec-edit](specification/spec-edit/SKILL.md)
- `$verify-finding` — [specification/verify-finding](specification/verify-finding/SKILL.md)
- `$write-specification` — [specification/write-specification](specification/write-specification/SKILL.md)
- `$code-style` — [communicate/code-style](communicate/code-style/SKILL.md)
- `$henrys-voice` — [communicate/henrys-voice](communicate/henrys-voice/SKILL.md)
- `$technical-writing` — [communicate/technical-writing](communicate/technical-writing/SKILL.md)
- `$unslop` — [communicate/unslop](communicate/unslop/SKILL.md)
- `$writing-guide` — [communicate/writing-guide](communicate/writing-guide/SKILL.md)
- `$conclude` — [finding-solutions/prove-result/conclude](finding-solutions/prove-result/conclude/SKILL.md)
- `$done-enough` — [working-principles/done-enough](working-principles/done-enough/SKILL.md)
- `$test` — [finding-solutions/prove-result/test](finding-solutions/prove-result/test/SKILL.md)
- `$validate` — [finding-solutions/prove-result/validate](finding-solutions/prove-result/validate/SKILL.md)
- `$design-rsi-loop` — [agentic-workflows/compose/design-rsi-loop](agentic-workflows/compose/design-rsi-loop/SKILL.md)
- `$design-workflow` — [agentic-workflows/compose/design-workflow](agentic-workflows/compose/design-workflow/SKILL.md)
- `$evaluate-workflow` — [agentic-workflows/compose/evaluate-workflow](agentic-workflows/compose/evaluate-workflow/SKILL.md)
- `$run-workflow` — [agentic-workflows/compose/run-workflow](agentic-workflows/compose/run-workflow/SKILL.md)
- `$workflow-explain` — [agentic-workflows/compose/workflow-explain](agentic-workflows/compose/workflow-explain/SKILL.md)
- `$adversarial-review` — [working-principles/adversarial-review](working-principles/adversarial-review/SKILL.md)
- `$ask-first` — [human-prompts/define-the-problem/ask-first](human-prompts/define-the-problem/ask-first/SKILL.md)
- `$bounded-execution` — [agentic-workflows/manage/execution/bounded-execution](agentic-workflows/manage/execution/bounded-execution/SKILL.md)
- `$bulk-read` — [finding-solutions/inspect/repository/bulk-read](finding-solutions/inspect/repository/bulk-read/SKILL.md)
- `$code-tour` — [communicate/teaching/code-tour](communicate/teaching/code-tour/SKILL.md)
- `$comprehensive-testing` — [finding-solutions/prove-result/comprehensive-testing](finding-solutions/prove-result/comprehensive-testing/SKILL.md)
- `$diagnose` — [finding-solutions/inspect/problems/diagnose](finding-solutions/inspect/problems/diagnose/SKILL.md)
- `$done` — [finding-solutions/prove-result/done](finding-solutions/prove-result/done/SKILL.md)
- `$glossary` — [agentic-workflows/understand-this-project/glossary](agentic-workflows/understand-this-project/glossary/SKILL.md)
- `$implement` — [implement/implement](implement/implement/SKILL.md)
- `$implementation-desk-check` — [finding-solutions/prove-result/desk-check](finding-solutions/prove-result/desk-check/SKILL.md)
- `$inspect-repo` — [finding-solutions/inspect/repository/inspect-repo](finding-solutions/inspect/repository/inspect-repo/SKILL.md)
- `$integrate` — [implement/integrate](implement/integrate/SKILL.md)
- `$pattern-write` — [implement/pattern-write](implement/pattern-write/SKILL.md)
- `$procedural-task-entry-points` — [implement/procedural-task-entry-points](implement/procedural-task-entry-points/SKILL.md)
- `$reproduce` — [finding-solutions/inspect/problems/reproduce](finding-solutions/inspect/problems/reproduce/SKILL.md)
- `$scientific-literature-review` — [science/literature-review](science/literature-review/SKILL.md)
- `$show-me-your-work` — [agentic-workflows/manage/execution/show-me-your-work](agentic-workflows/manage/execution/show-me-your-work/SKILL.md)
- `$simplified-technical-english` — [communicate/simplified-technical-english](communicate/simplified-technical-english/SKILL.md)
- `$teach` — [communicate/teaching/teach](communicate/teaching/teach/SKILL.md)
- `$test-driven-development` — [implement/test-driven-development](implement/test-driven-development/SKILL.md)
- `$verbosity-review` — [communicate/verbosity-review](communicate/verbosity-review/SKILL.md)
- `$vertical-slicing` — [implement/vertical-slicing](implement/vertical-slicing/SKILL.md)
- `$workflow-ontology` — [agentic-workflows/understand-this-project/workflow-ontology](agentic-workflows/understand-this-project/workflow-ontology/SKILL.md)
- `$workflow-structure` — [agentic-workflows/compose/workflow-structure](agentic-workflows/compose/workflow-structure/SKILL.md)
- `$write-concisely` — [communicate/write-concisely](communicate/write-concisely/SKILL.md)

## Project-specific skills

Agents may write new project skills only under .agents/skills/project-approved-agent-skills/proposed-for-approval/. The workflow loader ignores that directory. A human must review and move an accepted skill into approved/ before workflows can use it.
