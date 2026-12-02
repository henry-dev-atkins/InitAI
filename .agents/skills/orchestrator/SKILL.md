---
name: orchestrator
description: Manage spec-convergence through the generic InitAI graph scheduler. Use to review spec conformance, collate and select workstreams, plan and independently review, implement and independently review, and repeat until fresh full conformance passes.
---

## Invocation boundary

Use the standard `spec-convergence` graph through `$run-workflow`. Require `.codex/ai_space/SPEC.md` or concrete explicit human requirements. Otherwise report BLOCKED. The orchestrator manages work; it does not implement project source while orchestration is active. Ordinary tasks use `$design-workflow`.

# Orchestrator Procedure

Counterexample-guided convergence toward specification conformance: each evidence-backed misalignment from `$conformance` is a practical counterexample to the claim that the repository satisfies the specification.

1. Start `python initai.py run start spec-convergence --objective "..." --write-scope PATH` for authorised narrow product paths. Run the goal and independent full conformance stages. Do not invent authority.
2. If findings remain, pause and drain. Use `$outcome-decomposition` and `$select-ready-work` to group independent durable outcomes and select useful work. Represent necessary work in the DAG: planning, independent plan review, implementation, independent implementation review, fresh full conformance. The plan must be accepted before writes; rejected plans or implementation return to planning. Parallel work needs disjoint scopes and resources.
3. Use `run revise` with a complete revised definition and reason. Preserve valid work and frozen criteria. Add or reopen stages only where evidence warrants it. Use distinct actual worker IDs and `independent_of` for reviews; respect claim packets and scopes. Use `$run-workflow` for dispatch and results. Never edit runner state or pretend an agent ran.
4. After writes, use a new independent full conformance stage depending on all writers and reviews. Return nonempty coverage and `full_conformance: true` only for an actual complete clean review with no findings. If issues remain, revise and continue until achieved or genuinely blocked. The terminal gate must cite evidence for all accepted criteria. Do not merely stop because a round ended.
5. A prior specialised runner session must be drained before using the generic engine; its state is not interchangeable. The retained older runner is for compatibility pending migration verification only.

Use `$bulk-read` for bounded factual reads. Use `$pattern-write` only for one planned mechanical file change. Supporting skills do not replace independent review.

## Agent hierarchy

Indentation means ownership/delegation. A deeper level is an agent or sub-agent working for the level above it. This is an ownership view; the DSL defines operation order.

```text
USER: project intent and authority
    ORCHESTRATOR: checked dispatch and session control
        CONFORMANCE REVIEW AGENT(S): full scope evidence
            Optional read-only sub-agents: bounded inspection
        COLLATION / SELECTION: orchestrator skills within claimed tasks
        PLANNING AGENT: one selected workstream
            Optional supporting skills: first-principles, bounded-execution, plan-desk-check
        PLAN REVIEW AGENT: independent judgement of the current plan
            Optional review lenses: plan-preflight, change-impact-analysis, plan-elegance, peer-review
        IMPLEMENTATION AGENT: one accepted current plan
            Relevant implementation skills and bounded read-only sub-agents
            plan-sub: local execution decomposition only
        IMPLEMENTATION REVIEW AGENT: independent evidence and exact verdict
```
### Diagram
```text
USER: input prompt
|
v
ORCHESTRATOR
    |
    +-> CONFORMANCE REVIEW AGENT(S)
    |       |
    |       +-> optional read-only sub-agent(s) for bounded inspection
    |       |
    |       +-> output: misalignments
    |
    +-> $outcome-decomposition
    |       |
    |       +-> output: independent workstreams
    |
    +-> $select-ready-work
    |       |
    |       +-> output: selected workstreams
    |
    +-> PLANNING AGENT per selected workstream
    |       |
    |       +-> $plan
    |       |       |
    |       |       +-> optional supporting skill
    |       |           $first-principles
    |       |           $bounded-execution
    |       |
    |       +-> output: plan
    |
    +-> PLAN REVIEW AGENT per plan
    |       |
    |       +-> $plan-review
    |       |       |
    |       |       +-> optional review lens
    |       |           $plan-preflight
    |       |           $change-impact-analysis
    |       |           $plan-elegance
    |       |           $peer-review
    |       |           maintenance review skills
    |       |
    |       +-> output: ACCEPT / REJECT / BLOCKED
    |               |
    |               +-> REJECT -> planning agent replans that workstream
    |
    +-> PARALLEL IMPLEMENTATION AGENT(S)
    |       |
    |       +-> accepted plan is fixed authority
    |       |
    |       +-> any useful implementation skill
    |       |       $adversarial-review
    |       |       $vertical-slicing
    |       |       $test-driven-development
    |       |       $comprehensive-testing
    |       |       $plan-sub for local execution decomposition only
    |       |
    |       +-> output: code + validation facts
    |
    +-> IMPLEMENTATION REVIEW AGENT per implemented workstream
            |
            +-> output exactly:
                ACCEPT_IMPLEMENTATION
                REJECT_IMPLEMENTATION
                BLOCKED
                    |
                    +-> REJECT_IMPLEMENTATION -> planning failure -> replan

After the selected workstreams finish, return to SPEC REVIEW.
If SPEC REVIEW returns no misalignments, report DONE.
```


The runner counts registered live workflow and supporting agents against the configured capacity. Open each instance before claim and close it after it becomes idle. Reserve every DSL operation before dispatch. Supporting agents stay inside the parent task's reserved scope and cannot create a new workflow stage.

## Judgement inside operations

Conformance review must cover the whole relevant authority. Each finding needs a stable ID, exact authority, repository evidence, expected and actual behaviour, and severity. Aim for maximum discovery so that a clean result is meaningful. Use `$finding-verification` only when evidence is disputed, weak or ambiguous. Missing findings or an incomplete review is not `PASS`.

Collation uses `$outcome-decomposition`. Split only genuinely independent durable outcomes. Required tests, config changes and behaviour documentation may remain supporting changes within the capability workstream. Each current finding has one owning workstream; represent dependencies between workstreams explicitly rather than duplicating finding ownership. Keep one Primary Work Type and one Workflow Class per workstream.

Selection uses `$select-ready-work`. Prefer the largest useful ready workstreams: material spec misalignment, work that unblocks others, then core behaviour before cleanup. Capacity is a limit, not a target. Never split, duplicate or invent work to fill it. Do not select blocked dependencies.

Planning uses `$plan`. 
Include source findings verbatim, exact spec authority, one outcome, bounded write scope, read assumptions, ordered steps, meaningful validation, protected invariants and prohibited shortcuts. 
Include a command manifest with a timeout from 1 to 300 seconds for every command. 
Declare shared git/GPU resources consistently. Include the exact `Findings`, explicit review-evidence sections, `Plan Quality Review`, `Am I going in Circles?`, elegance, and final `In-Plan Review Evidence Table` sections. A final plan must answer `No` to the elegance question; `Yes, ...` requires replanning.
The summary table must use Y/N values and end the plan. 
Mandatory preflight runs before semantic review. 
The structured packet points to the plan and carries complete finding records. 
Every revised plan needs a new plan ID within its workstream and independent review. 
Never reuse an earlier ID for that workstream.

Plan review uses `$plan-review` on the current saved plan. The reviewer must be a different actual instance from its planner. Preflight follows the workflow file: optional may be `SKIPPED`; required must `PASS`. Known mechanical defects require correction. `$parallel-safety`, `$plan-elegance`, `$change-impact-analysis`, `$peer-review` and maintenance skills remain useful supporting lenses. Command manifests and old ledgers are used only when the accepted plan requires them.

Implementation follows the accepted current plan. Relevant implementation skills and `$plan-sub` may help within that authority. Material scope or requirement changes return to planning. Run the reviewed command manifest and submit its validation ledger. The external worker runs commands. The runner checks the ledger, current tree and declared changes.

Implementation review uses a different actual instance from the implementer. It checks the work against the current accepted plan, source findings, scope and meaningful validation. Return `ACCEPT_IMPLEMENTATION`, `REJECT_IMPLEMENTATION` or `BLOCKED` through the result contract. Passing exit codes alone do not prove useful validation.

## Parallel work and stale plans

Use the DSL's capacity, declared read/write scopes and shared resources. Global and planning operations hold conservative repository-wide read reservations. Implementation review holds the plan's read and write scopes as read reservations. This may serialise tasks whose independence has not been established.

Identify semantic dependency conflicts as well as path overlaps. Serialise uncertain cases or use `$parallel-safety`. Scope declarations schedule work; they do not grant filesystem or tool permissions. Use the existing sandbox and `AGENTS.md` authority rules for actual access.

Submitted implementation changes invalidate other pending plans whose declared read/write scopes overlap. Interrupted or blocked implementation uses its whole write scope because its partial changes are unknown. The affected work returns to planning with the invalidation reason. A changed plan file cannot retain its old acceptance.

After source changes outside this protocol, stop active work, explicitly release outstanding claims as needed, and use `invalidate` before trusting any saved acceptance or completion. The runner cannot detect unreported edits. Changed workflow configuration or spec authority requires a new explicit session.

## Failure discipline

Implementation failure is always planning failure, either in the plan itself or in campaign/orchestration after multiple failures. A rejected implementation returns to planning. Reviewer next-step text is evidence only; it cannot authorise an ad hoc repair phase.

Do not create repair phases, fix-forward packets, emergency patch stages or special retry workflows. Source-writing tasks are never retried automatically. After an interrupted task, `release` records a block. Resolve the exact need and use `resume` with an explicit reason; an interrupted implementation resumes through planning.

A tooling/access failure before source edits may retry once within this explicit protocol. `BLOCKED` is for unavailable authority, tooling, data or a safe execution path. A blocked task is not an accepted task and cannot make a session complete.

After repeated failure ask:

- `Am I going in Circles?`
- `Is there a more elegant way of doing this?`

Use `$diagnose`, `$first-principles` or `$strategy-review` when the workstream boundary, plan or campaign direction is wrong. Then return to the same simple loop.

Workers may use safe local git only when the accepted plan authorises it. Safe local git includes local branches, worktrees, stage, commit, merge and rebase. Serialise git work when shared checkout state can change. Do not push, clean, hard reset, restore or discard paths unless the human explicitly authorises that exact action.

## Session memory and progress

Use the minimal session layout in `.agents/workflow/README.md`: runner state, current plans, result packets and required evidence. Add readable findings or workstream summaries only when they help review or resumption. Do not require old ledgers, snapshots or requirement registers by default. These files are durable memory, not a second product authority.

When the human requests `$progress-report`, delegate it to `progress-reporter`. Pass the explicit session path, report timestamp and supplied chat timestamps. The worker may read session evidence and write only that session's `progress_reports/` directory. The report is optional and adds no stage to the convergence loop.
