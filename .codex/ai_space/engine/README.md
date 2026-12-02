# InitAI graph engine

Python 3.11+; standard library only. Run commands from the repository root. The engine is an agent-driven scheduler and compiler, not a model API or sandbox. New spec-convergence runs use the generic scheduler. The earlier runner remains at `.agents/workflow/run.py` as a compatibility fallback pending parity verification.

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

Use the actual returned run ID for `run next RUN` (dispatch, collect, recover or finish hints), `run ready RUN`, `run status RUN`, `run visualise RUN --format svg`, `run evaluate RUN`, `run pause RUN`, `run resume RUN --restart` or `run resume RUN --selective` and `run cancel RUN`. `--selective` invalidates affected completed nodes and their descendants by recorded read/write scopes. Broad read scopes cause conservative invalidation. `--revalidated` is permitted instead of restart only when the repository has not changed and evidence has actually been rechecked. Pausing drains existing claims; cancelling does not forcibly stop agents. `run release RUN NODE --token TOKEN --reason REASON --worker-stopped` is for an interrupted worker that has actually stopped. Never release a live worker's reservation.

`run start` accepts `--inputs path.json` (an object matching the declared inputs) plus optional `--objective`. Supply explicit narrow `--write-scope` values for write stages. Every write stage requires explicit caller `--write-scope`; literal template paths can only narrow that authority. Temporary files under `temp/` are audited like other product paths. Claims for diagnostic, test, mathematical and trial stages include a private `scratch_path`; use it for isolated outputs. Use the session area for result packets. Spec edits also require explicit `--spec-edit-authorised`. Repository-wide write scopes including the engine, sessions or learning store are rejected. Tests and benchmarks that generate durable files require an appropriate write stage or authorised session output, not undeclared side effects.

## Building blocks

`engine/stages.toml` defines what a stage produces; `artifact-contracts.json` defines its structured output fields. Native skills remain in `.agents/skills/`; `engine/skill-contracts.json` maps skills to known stage types. Native agents remain in `.codex/agents/`; `engine/policy.toml` records effect capabilities and reasoning profiles. A skill not yet typed can be selected with explicit `allow_untyped_skills = true`, after semantic review. Additional methods can be combined with a typed skill. Skills are independently callable outside the engine.

Workflow definitions (TOML or JSON) live in `workflows/{standard,project,discovered}`. `workflow list` discovers them on demand. `workflow retain PATH` stores a deduplicated, review-required candidate; new custom definitions are also retained automatically at run start unless `--no-retain`. Prefer `procedure` for reusable node methodology; retain it verbatim. Legacy literal objectives are retained only if `reusable_objective = true`; otherwise the candidate records the omitted node IDs in `workflow.unclassified_objectives` and cannot start until a curator has reviewed the original definition, migrated the procedure or supplied parameters, and removed that marker. Narrow literal scopes become required input parameters, explicit empty scopes remain empty, and the candidate is recompiled before retention. Privacy and semantic review remain required before reuse. Inputs are separate and never copied into retained definitions. Do not embed secrets or task-specific text in a reusable definition. Inspect candidates for private or task-specific literal objectives and scopes before promotion. To promote, review the definition and evidence, copy a curated version with a distinct ID into `workflows/project/`; never overwrite the standard or an executing definition. There is no automated promotion or model training.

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

Each node has an ID, stage, one or more actual skills, agent, executor mode, dependencies and input bindings. Inputs reference `$input.NAME` or `ANCESTOR.OUTPUT`. Optional `read`, `write`, `resources`, `profile`, `max_attempts`, `independent_of`, `objective` and `allow_untyped_skills` qualify execution. Optional `input_types` maps an input binding to its expected artifact name. `when` maps a direct dependency to the required output outcome; skipped inputs must be explicitly listed in `optional_inputs` for a join to consume them as null. `recover_from` names an ancestor and `max_recoveries` limits targeted retry. Scope defaults to whole-repository read; write stages default to the caller's `$write_scope`. To safely parallelise writes, bind different concrete narrow scopes. `resources` names are exclusive across claims. A distinct actual worker is required for independent review. `self` denotes the current agent; other agents use delegated execution. Profiles guide the orchestrator but do not force model names or bypass provider limits.

The completion node must be a gate that depends transitively on all nodes. `[repeat] max_iterations = 3` permits a bounded repeat when the terminal gate returns `retry`. Ordinary node retries require `max_attempts > 1`. The graph is acyclic; repeating it is a new iteration. Non-repeating child workflows may be composed using `workflow = "research"` on a node instead of stage/skill/agent fields, with explicit input bindings and dependencies; compilation expands the child into namespaced nodes. Use separate runs for repeating subworkflows and convergence.

## Expansion and visualisation

After a list-producing stage has completed, pause and drain the run. Then use `python initai.py run expand RUN --source audit --field findings --workflow research --join done --max-instances 20`. The child must accept objective and context; the concrete item is passed as context. Expansion adds children before the pending terminal gate and preserves existing authority. Resume the run after inspecting the expanded graph. Child repetitions and arbitrary in-flight graph edits are not supported.

Visualisation detail views include `dataflow`, `resources` and `timing` (run only), in addition to skills, agents and stages. Recovery/condition annotations are included in each format.

## Agent execution protocol

1. `run ready RUN` returns schedulable nodes. `run claim RUN NODE --worker REAL_ID` returns a private token, resolved inputs, exact skill and persona paths, scopes and output contract. Use actual native worker IDs, not invented labels to simulate review independence.
2. Execute only this stage. Submit a result file under the session workspace, for example:

```json
{"verdict":"pass","output":{"findings":[{"path":"src/parser.py","observation":"Input is parsed twice"}],"limitations":[]},"evidence":[{"kind":"observation","detail":"Inspected both parser call sites in src/parser.py"}],"changed_files":[]}
```

3. `run complete RUN NODE --token TOKEN --result FILE` checks token, verdict, evidence shape, declared paths and observed repository changes. `done` is required at the terminal gate, including an explicitly partial or inconclusive terminal assessment; non-success verdicts (`blocked`, `fail`, `retry`) require a reason. Report exact changes, including moved files. Semantic evidence quality remains the reviewer's job. The CLI does not create agent responses or treat a mock result as real evidence.
4. Run state persists under `sessions/state.json`. Each run holds its graph, inputs, node outputs, history, fingerprint of selected capabilities, and events. `run visualise` shows actual status; `run evaluate` reports execution counts, stage outcomes, recovery counts, estimated current-iteration critical path and worker seconds. These metrics are based on claim timestamps, not provider token usage. Do not hand-edit the ledger. Result files and visual output are not evidence until checked. The runner audits in-repo changes but does not intercept platform writes or prove their attribution in concurrent processes.

`spec-convergence` is a standard generic graph. It starts with goal and full conformance; when findings remain, revise the remaining graph to include accepted planning, implementation, independent review and a fresh conformance stage. A successful terminal assessment requires coverage, `full_conformance: true`, no findings, and independent review after all writes. The older runner is not the default and must be drained before starting a new graph. Its state is not interchangeable.

## Learning policy

`AI_LEARNINGS.md` is curated cross-project workflow knowledge, not project details. `$propose-learning` creates candidates. `learning propose RUN --candidate candidate.json` (or `learning propose direct` for atomic direct work) requires `observation`, `evidence`, `workflow_implication`, `transferability`, `proposed_change`, and `destination` (skill, workflow, engine, persona, routing or learnings). Only general learnings can be promoted to the Markdown log. `learning list` inspects candidates. `learning curate ID --decision promote --reason REASON --human-approved` requires actual user approval; reject/reclassify are alternatives. The flag records caller attestation, not authentication. Project knowledge belongs in `PROJECT_CONTEXT.md`. No candidate is required at session end.

## Verification

```sh
python -m unittest discover -s .codex/ai_space/tests -v
python -m unittest discover -s .agents/workflow/tests -v
```

Use the existing native Codex isolation and permissions controls. Repository audits and advisory locks cannot enforce OS-level isolation or authenticated agents. Do not run with broad host access. See `REVIEW_NOTES.md` for scope and test coverage.

## V4 contracts (retained)

Start new graph runs rather than resuming V3 session state; schemas and gate semantics have changed. Preserve the old state as a private archive outside the active sessions directory. No data migration is provided.

A goal stage returns `criteria` containing objects such as `{"id":"C1","criterion":"Parser accepts valid input","required":true,"verification":"Integration test"}`. The claim packet for a gate exposes qualified criterion IDs (e.g. `goal:C1`) and available evidence references. A gate must assess exactly those IDs. For a graph without a goal, the caller objective is the required fallback criterion. Example gate payload:

```json
{"verdict":"done","output":{"outcome":"achieved","criteria":[{"id":"goal:C1","status":"pass","evidence_refs":["validate:1"]}],"remaining":[],"remaining_optional":[]},"evidence":[{"kind":"observation","detail":"Reviewed the acceptance evidence against the goal."}],"changed_files":[]}
```

`remaining` means required unfinished work. Outcomes are achieved (legacy aliases complete/answered/not_applicable still require every required criterion to pass), partial, inconclusive, blocked, failed. The `completed` run status is reserved for achieved outcomes. A test or audit may report negative findings as successfully executed; validation must pass before achievement. A cited command must have its expected exit code (default zero); reproduction may deliberately expect failure. File evidence is hashed when accepted and omitted from later references if its bytes change. These are consistency checks, not independent proof of evidence authenticity.

Cross-run changes mark overlapping completed artifacts and dependent results stale. Drain the run and use `resume --selective` to recompute affected results; broad scopes may invalidate conservatively. Use `workflow conflicts WORKFLOW --inputs INPUTS.json --write-scope PATH` to identify independent nodes with conflicting reservations. Custom scopes can reference `$input.NAME` where the input is a path or a list of paths, but all durable writes still need explicit caller authority. The built-in experiment and optimisation trials use isolated per-claim scratch outputs, and optimisation applies the selected result separately. Scratch paths are logical allocations, not enforced OS capabilities. The engine cannot monitor all writes inside excluded runtime paths, intercept transient modifications or prove attribution by process.

Use `primary_skill`, `supporting_skills` and `review_lenses` instead of `skills` when roles matter; independent results remain separate graph nodes. Skill contracts may declare `requires_artifacts`. `workflow-definition` results must include the full `definition` object; it is compiled at submission.

`workflow catalogue --out temp/catalogue.html` renders an inspectable HTML library with recorded outcomes; `workflow list` includes run counts and achieved counts. Candidate retention validates structure but does not certify quality or automatically promote templates.

The standard RSI graph runs isolated trials, verifies reported numeric comparisons against the predeclared metric threshold and upstream measurements, and permits a durable apply only for accepted interventions. Rejected trials leave product files unchanged. Post-apply validation remains required; recovery of a failed applied intervention is agent-mediated and must be explicitly scoped. There is no automatic rollback or proof of measurement truth.

## V5 migration and stabilisation

Start fresh graph runs from V5. Do not resume V4 state: accepted criteria, verification references, scratch seals and RSI records now have different semantics. The original convergence runner is retained.

Goal criteria are stored separately in `accepted_criteria`, immutable across repeat, restart, targeted recovery and selective resume. For an executable acceptance obligation use:

```json
{"id":"C1","criterion":"Parser integration test passes","required":true,"verification":{"type":"stage_check","node":"validate","check_id":"parser-integration","expected":"pass"}}
```

The named node must be a downstream `test` or `validate` stage; its result `checks` includes `{ "id": "parser-integration", "criterion": "Parser integration test passes", "status": "pass", "evidence_refs": ["validate:1"] }`. The gate must cite the evidence from this check. Report actual commands and exit codes in the stage's evidence; command claims are still caller attestations, not automatically executed by the engine. A check that predates overlapping downstream durable writes cannot establish current behaviour. Textual verification remains supported for judgement-based obligations; exact criterion matches in current test evidence cannot be contradicted. Use structured verification for mechanical requirements.

`run next` returns `wait` if another claim holds resources and `blocked` for no executable work instead of an empty collection loop. A completed assessment with outcome `blocked` becomes a resumable blocked node. `when` validates its requested outcome against the source stage's declared outcomes.

Claim-local scratch is hashed at acceptance. Mutation of accepted scratch is detected on later claim/completion and stops execution; keep historical scratch until the run is archived. File evidence may refer to own scratch or accepted ancestors, not an active sibling's scratch. This does **not** enforce isolation of concurrent live workers or attribute their writes; use the platform's actual sandbox/isolated checkout for this.

`workflow conflicts spec-write --write-scope .codex/ai_space/SPEC.md --spec-edit-authorised` supports the same explicit authority flag as `run start`; it does not grant authority itself.

Standard RSI stores the original value, best accepted value, protocol and trial history in `rsi_state`. A post-apply `validate` artifact must include one finite `measurements` entry for the same metric and passing regression checks to advance the best value. A rejected or unvalidated intervention cannot claim achievement. A repeated comparison must use the same protocol and best baseline; if measurements drift, reconcile rather than silently rebase. Failed applied interventions require agent-mediated authorised recovery, not automatic rollback.

See `V5_REVIEW.md`, `ISSUE_SOURCE_STATUS.md` and `TEST_REPORT.md` for actual scope and limitations.


## Adaptive revision

Pause/drain the run (or use a drained terminal/blocked run). Copy its `definition` from `run status`, edit the remaining nodes and dependencies, and save it in an authorised session path. Then:

```sh
python initai.py run revise RUN --definition revised.json --reason "New finding changes approach" --reopen invalidated-node
python initai.py run resume RUN --revalidated
```

`--reopen` is repeatable. The entire definition is compiled and scope-checked, and the transaction retains unchanged, current completed nodes. Changed nodes, explicitly reopened nodes and dependent results are reset; removed and reset results remain in history. The terminal gate always re-runs. Original inputs, accepted goal nodes, structured verification obligations, write authority and repetition policy cannot be silently changed. Revisions of existing built-in bug-hunt/RSI workflows preserve their required named stages. A nested terminal is not supported by revision. New human requirements require a new explicitly authorised run. Review external evidence manually; the engine cannot observe remote system changes.

## Completion feedback

Use `$completion-review` after suspected stopping failures. See that skill for the role/text transcript and review JSON fields. `python initai.py learning completion-review direct --transcript FILE --reviews FILE --propose` reports reviewed rates and sends confirmed failures to existing learning candidates. The command never promotes proposals. Rate denominators count reviewed declarations or stopping points; unreviewed cases are not evidence of success. Use real agent benchmark evidence before adopting improvements.
