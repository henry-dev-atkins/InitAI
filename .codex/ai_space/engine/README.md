# InitAI graph engine

Python 3.11+; standard library only. Run commands from the repository root. The engine is an agent-driven scheduler and compiler, not a model API or sandbox. The original checked specification-convergence runner remains at `.agents/workflow/run.py`.

## User workflow

Give Codex an ordinary English objective. For nontrivial work, `$design-workflow` discovers available components, selects or creates a graph, validates it and explains it. `$run-workflow` executes its stages using the actual native agents. Simple work stays direct. The user need not write DSL.

## CLI

```sh
python initai.py registry
python initai.py workflow list
python initai.py workflow show bug-hunt
python initai.py workflow validate bug-hunt
python initai.py workflow visualise bug-hunt --format mermaid
python initai.py workflow visualise experiment --format html --out temp/experiment.html
python initai.py run start bug-hunt --objective "Fix the parser" --write-scope src
python initai.py run list
```

Use the actual returned run ID for `run ready RUN`, `run status RUN`, `run visualise RUN --format svg`, `run evaluate RUN`, `run pause RUN`, `run resume RUN --restart` and `run cancel RUN`. `--revalidated` is permitted instead of restart only when the repository has not changed and evidence has actually been rechecked. Pausing drains existing claims; cancelling does not forcibly stop agents. `run release RUN NODE --token TOKEN --reason REASON --worker-stopped` is for an interrupted worker that has actually stopped. Never release a live worker's reservation.

`run start` accepts `--inputs path.json` (an object matching the declared inputs) plus optional `--objective`. Supply explicit narrow `--write-scope` values for write stages. A literal write root in a template is not independent human permission; the designer must confirm it. Spec edits also require explicit `--spec-edit-authorised`. Repository-wide write scopes including the engine, sessions or learning store are rejected. Tests and benchmarks that generate durable files require an appropriate write stage or authorised session output, not undeclared side effects.

## Building blocks

`engine/stages.toml` defines what a stage produces. Native skills remain in `.agents/skills/`; `engine/skill-contracts.json` maps skills to known stage types. Native agents remain in `.codex/agents/`; `engine/policy.toml` records effect capabilities and reasoning profiles. A skill not yet typed can be selected with explicit `allow_untyped_skills = true`, after semantic review. Additional methods can be combined with a typed skill. Skills are independently callable outside the engine.

Workflow definitions (TOML or JSON) live in `workflows/{standard,project,discovered}`. `workflow list` discovers them on demand. `workflow retain PATH` stores a deduplicated, review-required candidate; new custom definitions are also retained automatically at run start unless `--no-retain`. Inputs are separate and never copied into retained definitions. Do not embed secrets or task-specific text in a reusable definition. Inspect candidates for private or task-specific literal objectives and scopes before promotion. To promote, review the definition and evidence, copy a curated version with a distinct ID into `workflows/project/`; never overwrite the standard or an executing definition. There is no automated promotion or model training.

A minimal reusable graph:

```toml
[workflow]
id = "inspect-only"
description = "Inspect a bounded issue and report evidence."
[inputs]
required = ["objective"]
[completion]
node = "done"
[nodes.inspect]
stage = "inspect"
skills = ["inspect-repo"]
agent = "self"
executor = "local"
read = ["."]
[nodes.inspect.inputs]
objective = "$input.objective"
[nodes.done]
stage = "conclude"
skills = ["conclude"]
agent = "self"
depends_on = ["inspect"]
[nodes.done.inputs]
objective = "$input.objective"
findings = "inspect.findings"
```

Each node has an ID, stage, one or more actual skills, agent, executor mode, dependencies and input bindings. Inputs reference `$input.NAME` or `ANCESTOR.OUTPUT`. Optional `read`, `write`, `resources`, `profile`, `max_attempts`, `independent_of`, `objective` and `allow_untyped_skills` qualify execution. Scope defaults to whole-repository read; write stages default to the caller's `$write_scope`. To safely parallelise writes, bind different concrete narrow scopes. `resources` names are exclusive across claims. A distinct actual worker is required for independent review. `self` denotes the current agent; other agents use delegated execution. Profiles guide the orchestrator but do not force model names or bypass provider limits.

The completion node must be a gate that depends transitively on all nodes. `[repeat] max_iterations = 3` permits a bounded repeat when the terminal gate returns `retry`. Ordinary node retries require `max_attempts > 1`. The graph is acyclic; repeating it is a new iteration. Non-repeating child workflows may be composed using `workflow = "research"` on a node instead of stage/skill/agent fields, with explicit input bindings and dependencies; compilation expands the child into namespaced nodes. Use separate runs for repeating subworkflows and convergence.

## Agent execution protocol

1. `run ready RUN` returns schedulable nodes. `run claim RUN NODE --worker REAL_ID` returns a private token, resolved inputs, exact skill and persona paths, scopes and output contract. Use actual native worker IDs, not invented labels to simulate review independence.
2. Execute only this stage. Submit a result file under the session workspace, for example:

```json
{"verdict":"pass","output":{"summary":"..."},"evidence":["Actual observed evidence"],"changed_files":[]}
```

3. `run complete RUN NODE --token TOKEN --result FILE` checks token, verdict, evidence shape, declared paths and observed repository changes. `done` is required at the terminal gate; non-success verdicts (`blocked`, `fail`, `retry`) require a reason. Report exact changes, including moved files. Semantic evidence quality remains the reviewer's job. The CLI does not create agent responses or treat a mock result as real evidence.
4. Run state persists under `sessions/state.json`. Each run holds its graph, inputs, node outputs, history, fingerprint of selected capabilities, and events. `run visualise` shows actual status; `run evaluate` reports execution counts. Do not hand-edit the ledger. Result files and visual output are not evidence until checked. The runner audits in-repo changes but does not intercept platform writes or prove their attribution in concurrent processes.

The specialised convergence runner is selectable as `spec-convergence`. `workflow show` returns its actual definition; `workflow validate` invokes its existing checker; Mermaid rendering includes its transition loops. Execute with `$orchestrator` and its original CLI. A shared project lock prevents simultaneous claims between the two engines. Drain before switching; after external changes, use the specialised runner's `invalidate` procedure and fresh conformance before accepting old evidence. Graph-to-graph claims share resource and scope reservations.

## Learning policy

`AI_LEARNINGS.md` is curated cross-project workflow knowledge, not project details. `$propose-learning` creates candidates. `learning propose RUN --candidate candidate.json` requires title, trigger, rule, reason, evidence, and seven criterion justifications (`workflow_specific`, `transferable`, `evidence_backed`, `actionable`, `nonredundant`, `worth_context`, `not_project_specific`). `learning list` inspects candidates. `learning curate ID --decision promote --reason REASON --human-approved` requires actual user approval; reject/reclassify are alternatives. The flag records caller attestation, not authentication. Project knowledge belongs in `PROJECT_CONTEXT.md`. No candidate is required at session end.

## Verification

```sh
python -m unittest discover -s .codex/ai_space/tests -v
python -m unittest discover -s .agents/workflow/tests -v
```

Use the existing native Codex isolation and permissions controls. Repository audits and advisory locks cannot enforce OS-level isolation or authenticated agents. Do not run with broad host access. See `REVIEW_NOTES.md` for scope and test coverage.
