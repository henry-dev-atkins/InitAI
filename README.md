# InitAI

My base AI starting point for my projects.

Copy `AGENTS.md`, `initai.py`, `.codex/` and `.agents/` into whatever
repo you are in. Merge `.gitignore` and repository settings deliberately.

## Multi-workflow quick start

Give the agent a plain-English objective. The agent uses `$design-workflow` to
select, adapt or compose the smallest adequate workflow, then `$run-workflow`
to execute it. Skills remain available for direct invocation. The standard
library includes spec writing, bug hunting, feature development, research,
experimentation, optimisation, maintenance, architecture, audit, planning,
math, readiness, recursive improvement, workflow design and strict spec convergence.

```sh
python initai.py workflow list
python initai.py workflow catalogue --out temp/catalogue.html
python initai.py workflow visualise bug-hunt --format mermaid
python initai.py registry
```

Workflows can be retained and reused; runs can be paused and resumed. See the
[graph engine guide](.codex/ai_space/engine/README.md) and
[review notes](REVIEW_NOTES.md). Python 3.11+ is required; no new dependencies.

## Strict specification-convergence workflow

This use case now starts through the generic graph scheduler, with strict
validation and fresh-conformance gates. The older runner is retained temporarily for migration verification. It is not required for other tasks.

Write your spec at `.codex/ai_space/SPEC.md`.

I use ChatGPT maxed out. Biggest model. Most reasoning. Q&A and brainstorm
style. My specs are normally 10 to 20k lines long. This is where you work out
what you actually want before six agents start having opinions about it.

Then write a prompt like this:

```
\goal Your [TERMINAL_CONDITION] is: "a 6 agent [SPEC_REVIEW] result which finds no difference between the spec and the repo". Please [ORCHESTRATE] until the [TERMINAL_CONDITION] is met.
```

Then come back in 10 to 20 days. Hopefully you have your spec. More likely,
you have your spec plus a useful list of things reality refused to cooperate on.

## The loop

```mermaid
flowchart LR
		A[Review spec] --> B[Find misalignments]
		B --> C[Collate independent workstreams]
		C --> D[Select the next batch]
		D --> E[Plan each workstream]
		E --> F{Review each plan}
		F -->|Rejected| E
		F -->|Accepted| G[Implement accepted plans]
		G --> H{Independently review implementation}
		H -->|Rejected| E
		H -->|Accepted| A
		A -->|No differences| I[Done]
```

The last review is always fresh. Something changed after the first review, so
the first review no longer proves anything.

## What each bit does

```mermaid
flowchart TB
		SPEC[.codex/ai_space/SPEC.md] --> ORCH[Orchestrator]
		RULES[AGENTS.md] --> ORCH
		TEAM[.codex/] --> ORCH
		SKILLS[.agents/skills/] --> ORCH
		RUNNER[.agents/workflow/] --> ORCH
		ORCH --> REPO[Your repo]
		ORCH --> SESSIONS[.codex/ai_space/sessions/]
```

- `AGENTS.md` has the rules, workflow names and definition of done.
- `.codex/ai_space/` has the spec, plans, reviews, evidence, handovers and TODOs.
- `.codex/` has the agents and their roles.
- `.agents/skills/` has the instructions for reviewing, planning and building.
- `.agents/workflow/` checks the workflow state, claims, scopes and handoffs.

The orchestrator does not get to mark its own homework. Plans are reviewed
before implementation. Implementations are reviewed by a different agent. A
rejected implementation goes back to planning. A clean full spec review is the
only `[DONE]`.

## Key skills

These are the ones that run the loop:

- `conformance` checks the repo against the full spec. It returns `PASS` or a
	list of findings.
- `outcome-decomposition` turns findings into independent workstreams.
- `select-ready-work` picks workstreams whose dependencies, scopes and shared
	resources do not collide.
- `plan` writes an implementation plan with scopes, validation and acceptance
	conditions.
- `plan-preflight` checks the mechanical bits before review.
- `plan-review` tries to reject the plan before anyone edits source code.
- `change-impact-analysis` works out what a change can break.
- `diagnose` finds the root cause when a failure needs investigation.
- `comprehensive-testing` decides what real evidence is needed.
- `done` checks the completion gate. It is only true after a fresh full clean
	conformance review.

The workflow uses these skills for specific jobs. They do not get to quietly
add new stages, widen a plan or turn a blocked task into a success.

## The DSL

The workflow DSL lives in `.agents/workflow/workflow.toml`. It is a small TOML
file for a fixed state machine. It tells the runner which role and skill own
each job, the verdicts each job may return, and where each verdict goes next.

```toml
version = 1
name = "spec-convergence"
max_agents = 6
preflight = "required"
independent_reviews = true
completion = "fresh_full_conformance"

[operations.conformance]
agent = "conformance-reviewer"
skill = "conformance"

[operations.conformance.transitions]
PASS = "done"
FINDINGS = "collate"
BLOCKED = "blocked"
```

The other operations are `collate`, `select`, `planning`, `plan_review`,
`implementation` and `implementation_review`. Their transitions make the loop
above. The runner rejects made-up operations, unknown roles, wrong verdicts,
missing evidence and unsafe scope overlaps.

Each agent returns a typed JSON result. For example, a clean conformance result
is only clean when it says it covered the full authority and gives an empty
findings list:

```json
{
	"operation": "conformance",
	"verdict": "PASS",
	"coverage": "full",
	"report": ".codex/ai_space/sessions/session__YYYYMMDD_HHMMSS/evidence/conformance-final.md",
	"findings": []
}
```

The runner stores session state under `.codex/ai_space/sessions/`. It reserves a task
before an agent starts it, records the result after it finishes, and asks what
is allowed next. It does not run models. It does not make judgement calls. It
just refuses to let the workflow pretend it happened.

## Using the runner directly

The runner needs Python 3.11+ and no third-party packages.

```sh
python .agents/workflow/run.py check --repo .
```

Start a session like this:

```sh
python .agents/workflow/run.py init --repo . --session .codex/ai_space/sessions/session__YYYYMMDD_HHMMSS
python .agents/workflow/run.py next --repo . --session .codex/ai_space/sessions/session__YYYYMMDD_HHMMSS
```

You probably want the orchestrator to run this instead of doing it by hand.
The details are in [.agents/workflow/README.md](.agents/workflow/README.md).

## The point

This is for big projects, long projects, research projects, or projects where
being subtly wrong is expensive. It is silly for a one-file script.

No stubs. No "looks good to me". No agent declaring victory because it made a
nice table. Keep going until the repo matches the spec.

## Codex compaction profiles

InitAI can install a global Codex compaction dispatcher with human-maintained profiles under `.codex/compaction/profiles/`.

```text
python -B .codex/ai_space/tools/configure_codex_compaction.py install
python -B .codex/ai_space/tools/configure_codex_compaction.py install --apply
python -B .codex/ai_space/tools/configure_codex_compaction.py verify
```

The dispatcher chooses one profile for each compaction and emits a shared continuation checkpoint. Installation changes the Codex user configuration, so `--apply` is required.




## V5 stabilisation

See [V5 review](V5_REVIEW.md), [verification report](TEST_REPORT.md), and [issue source status](ISSUE_SOURCE_STATUS.md). Start new graph sessions on V5; the acceptance and scratch contracts changed. The older convergence runner remains available only as a migration fallback; start new standard runs through the generic scheduler.

## Adaptive workflow and completion feedback

See [the engine guide](.codex/ai_space/engine/README.md) for `run revise` and `learning completion-review`. The native-agent benchmark is `.codex/ai_space/tools/native_benchmark.py`; use `--execute` only in an authorised isolated environment with Codex installed. See [correction report](CORRECTION_REPORT.md) for remaining verification and migration gaps.
