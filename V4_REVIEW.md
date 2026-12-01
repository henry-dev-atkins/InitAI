# InitAI v4 review branch

Based on the supplied v3 ZIP, compared with the original source ZIP. This is a full replacement tree, not a Git history. Review on a clean branch. Do not reuse old active graph sessions: preserve them separately as historical records. No product specification has been invented.

## Findings F33–F48

| Finding | Implementation and evidence | Disposition |
|---|---|---|
| F33 | Goal criteria now have stable IDs, required flags and verification obligations; gates must assess the exact IDs, reference known evidence and have no unfinished required work for achievement. Regression rejects replacement criteria, waived required criteria, failed command evidence and unknown refs. | Tested structural fix; truth and user-intent interpretation remain semantic. |
| F34 | Explicit achieved, partial, inconclusive, blocked and failed outcomes; unresolved mathematical verification cannot achieve a goal. Regression runs complete math graph with unresolved proof. | Tested. |
| F35 | Cross-run changes mark affected prior results and dependent results stale; in-flight completion cannot absorb stale upstream results; selective resume recomputes affected nodes. Reproduced race in regression. | Tested for recorded repository changes; conservative scopes and retrospective auditing remain. |
| F36 | Retention preserves empty scopes, parameterises narrow literal paths, preserves explicitly reusable procedure and recompiles candidate. | Tested. Candidate review still needed for semantic reuse/privacy. |
| F37 | Parameterised per-stage scopes, conflict preflight and scratch-only trial stages. Two experiment arms can hold simultaneous independent claims; separate custom writers tested. | Tested scheduler, not real parallel native agents. |
| F38 | Claim-local scratch path and minimal original diagnostic wording amendment. Durable changes audited separately. | Tested allocation and file evidence; OS enforcement and excluded runtime write attribution not provided. |
| F39 | Machine-readable prerequisites for experimental, mathematical and workflow-definition methods, typed artifacts and scope inputs. | Partial: not every original skill has a full semantic capability contract. |
| F40 | Negative test/review observations are distinct from failed execution; achievement rejects failed validation/review; direct dependent writers cannot proceed after a negative review. | Tested negative test; semantic review still required. |
| F41 | RSI trial is isolated; numeric improvement must match upstream observations and predeclared threshold, regression-free acceptance alone permits apply, independent post-apply validation. | Partial: no automatic rollback of a failed applied intervention, real trials or complete best-state tracking. |
| F42 | Primary/supporting/review-lens method roles in compiled packet; independent nodes remain explicit. | Tested. |
| F43 | Workflow library includes historical run counts and achieved/other terminal outcomes, used by designer as selection evidence. | Partial: no automatic semantic promotion, ablation or efficacy scoring. |
| F44 | `run next` supplies ready/collect/recover/finished hints; existing atomic claim and complete retained. | Tested; does not dispatch native agents itself. |
| F45 | Dedicated workflow-definition artifact with actual definition compiled at submission. | Tested malformed and valid definitions. |
| F46 | Gate references known upstream evidence or current evidence; expected command exit code consistency; file hashes captured and changed files excluded from later refs. | Tested; reports not independently authenticated. |
| F47 | Learning proposals can be made for direct atomic invocations. | Tested. |
| F48 | Static HTML catalogue of definitions and diagrams with run statistics. | Tested. |

## Source fidelity and preservation

All 64 original skill identities remain, with 98 total skills. Comparing normalised text against the original ZIP, 44 original skills are unchanged in v4; the other 20 include the cumulative v2/v3 changes (path migration, invocation boundaries and extracted convergence adapters). Relative to the supplied v3 ZIP, only 11 skill files were edited, listed below. AGENTS.md and existing persona definitions are unchanged from v3. No skill has been deleted or wholesale replaced in this revision.

- planning/define-goal: adds stable goal artifact format.
- working/diagnose: adds one scratch-path qualification to the existing temporary diagnostics rule.
- workflows/run-workflow: documents actual updated execution protocol.
- workflows/design-workflow: strengthens composition, selection, conflict preflight and workflow-definition contract.
- workflows/design-rsi-loop and evaluate-workflow: quantitative intervention methodology and decision contract.
- research/run-experiment and experiment-design: scratch isolation, metric and protocol rules.
- reasoning/brainstorm and outside-the-box: technique selection and testable reframing.
- validation/done-enough: maps the product-oriented judgement to the terminal contract.

GitHub issues #15 and #18 and the repository issues API were retried and unavailable. The original issue bodies/comments, mathematical source prompts, Jane Street and Blueprint material cannot be recovered from the ZIPs. Do not treat F01 or issue-specific source requirements as closed. No missing verbatim text was invented. See REVIEW_NOTES.md for the inherited F01–F32 assessment; F08, F14–17, F20, F22–23 and F25 have been further improved as described above. Full skill atomicity, multi-repo scheduling, unified runner, native Codex and Windows, behavioural comparisons and ablations are still outstanding. Existing specialised convergence is preserved rather than replaced with weaker gates.

## Design decisions and limitations

The graph engine remains standard-library Python and a deterministic scheduler, not a native agent runtime or a security boundary. It cannot authenticate actual workers, independently prove reported evidence, intercept filesystem writes or guarantee OS isolation. Scratch is an allocated location, not a sandbox. Explicit user approval is still needed for product and specification changes; caller attestation is not authenticated consent. New engine scopes also protect harness instruction and control files; edit the harness through an explicitly authorised separate maintenance process. No automatic rollback is performed on user changes. A successful trial is applied separately and post-apply failures require scoped recovery. The full original behavioural suite did not finish within the execution limit. This is a tested review candidate, not a perfect or production-certified repository.
