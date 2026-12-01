# V5 stabilisation review

Base: supplied InitAI-v4-repository.zip. Original uploaded ZIP was also inspected for skill fidelity. V5 is a focused review candidate, not a claim of perfect or production-certified execution. No new skills, personas, stage types or workflows have been added. All 98 V4 skill identities and 18 personas are retained; root AGENTS.md and all original personas are unchanged from V4. See SKILL_FIDELITY.md for the comparison against the original.

## Findings from V4

| ID | Disposition | Evidence and limits |
|---|---|---|
| F49 | Fixed for structured verification and reproduced text-match case | Named check binding, referenced evidence, historical-check rejection; real failing and passing subprocess scenarios. Text-only judgement remains semantic; reported command evidence is not independently authenticated. |
| F50 | Fixed | Goal criteria stored separately and preserved across restart/recovery; regression test. |
| F51 | Fixed for standard RSI | Rejected intervention cannot claim improvement; post-apply measurement and regression checks required. |
| F52 | Fixed for reproduced blocked terminal case | Blocked assessment becomes a blocked node and explicit resume retries the gate. Next action distinguishes resource wait from impossible work. |
| F53 | Fixed | Compiler checks known outcome enumerations; typo regression. General semantic branch coverage still requires designer review. |
| F54 | Partial | Hash seal for accepted scratch and ancestor/own evidence restriction. Live concurrent writers cannot be distinguished by polling; OS-level worker isolation remains required. |
| F55 | Fixed for explicit reusable procedure; conservative for ambiguous literals | `procedure` preserved, existing template wording moved unchanged into that field, ambiguous candidates blocked until curated. Automatic semantic generalisation is not claimed. |
| F56 | Fixed | Conflict preflight takes same spec authority flag; CLI regression. |
| F57 | Improved, partial | Actual product subprocess and file mutation tests; additional scenario tests. Full live agent workflows still unverified. |
| F58 | Partial | Standard RSI stores original/best and trials, accepts post-apply measurements only, preserves rejected trial baseline; no automatic rollback, protocol assumes stable comparable measured values. |
| F59 | Unverified | No native Codex executable or authorised provider execution available. Existing native delegation contract retained. |
| F60 | Unverified | No live ablations; benchmark plan below. |
| F61 | Blocked | See ISSUE_SOURCE_STATUS.md. No substitute skill text invented. |
| F62 | Deferred | Retain the two engines until actual behavioural parity is demonstrated. |

Previous unresolved F01–F48 remain subject to the prior review register. In particular multi-repo execution, complete atomicity of every original skill, native discovery/delegation, issue-source fidelity and engine unification are not newly certified. V5 changes no sandbox permissions. The application runner cannot enforce actual host isolation or prove semantic validity of agent statements.

## Decisions without explicit implementation guidance

- Prefer compatibility with existing textual goal criteria while adding a structured `stage_check` verification contract for executable obligations. Legacy textual matching is not a substitute for explicit obligations. Required criteria cannot silently be rewritten during a run.
- Preserve template procedures in a separate field, with a review-required blocking marker for ambiguous discarded literal objectives. Do not guess which user-specific text is safe to recycle.
- Use hashes to seal accepted scratch and reject unrelated scratch evidence, rather than pretend to authenticate process-level attribution. Keep old scratch evidence until archiving; after detected contamination, stop and investigate rather than overwrite it.
- Keep RSI measurement bookkeeping simple and fail closed on unexplained baseline drift or failed application. Rollback is deliberately authorised and agent-mediated, not automatic destructive reversion.
- Preserve the original specialised convergence runner and all existing skills, agents and workflows. Avoid new features beyond the reproduced issues.

## Product validation plan (not executed live)

Use disposable, scoped Git checkouts with actual native agent execution and no unnecessary host permissions. Run comparable models, reasoning budgets and repeat trials against native Codex, original InitAI and V5. Keep task prompts, test commands and scoring criteria fixed. Compare pass rates, introduced regressions, changes outside scope, human interventions, total time, token counts if exposed and unnecessary work. For ablation, compare no skill vs original skill vs selected combination while holding the task and budget fixed. Save actual logs and command output, not invented agent identities or timings.

| Task | Observable success |
|---|---|
| Trivial label fix | Correct label and passing existing check; no unnecessary graph or agent dispatch. |
| Parser defect | Reproduce, fix root cause, independent regression command passes. |
| Independent findings | Resolve each finding with distinct non-conflicting scopes; final integration checks pass. |
| Experiment | Separate protocol arms with identical controls; actual output and measurements; no product mutation during trials. |
| Maths | Verified argument or explicit unresolved obligations; no false solved claim. |
| RSI | Measured accepted improvement with passing regression checks; rejected trial never replaces best state. |
| Workflow reuse | Fresh task using retained procedure and concrete parameters, same expected execution semantics. |
| Pause/resume | Blocker resolved or explicitly reported, correct next action, immutable goal, refreshed affected evidence. |

Start fresh V5 graph sessions. Keep V4 state private outside active runtime if needed. Review the test report before merging.
