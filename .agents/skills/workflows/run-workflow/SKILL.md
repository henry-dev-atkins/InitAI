---
name: run-workflow
description: Execute a validated InitAI workflow using actual local or delegated workers and evidence-backed stage results.
---

# Objective

Execute the caller's selected workflow. Return the requested outcome, evidence and any unresolved blockers. No workflow is required for simple direct skill use.

# Inputs

Selected workflow ID or repository-relative definition, concrete task inputs, accepted write scopes, available native agents, and user objective.

# Procedure

1. Inspect and validate the selected definition; for nontrivial work show its generated diagram. `spec-convergence` now runs on the generic scheduler; load `$orchestrator` for its strict conformance method. Never substitute a weaker completion gate. Do not mix with an unfinished older runner session.
2. Run `python initai.py run start WORKFLOW --objective "..."` with `--inputs` for further parameters and one `--write-scope PATH` for each authorised write root. Only use `--spec-edit-authorised` after explicit user authorisation. Do not widen scope to satisfy a template.
3. Use `run next RUN` for ready work, collection or recovery instructions, and `run claim RUN NODE --worker ACTUAL_ID` for the atomic claim. Respect global resource reservations. Open the returned skill and persona paths and perform only the claimed objective with resolved inputs. Run local stages yourself. For delegated stages use the native platform to spawn the selected persona with its assigned skills, actual scopes and input packet; wait for the real result. Never fabricate a worker or claim independent review without actual separation. Use unique identifiers for actual instances. Routing profiles are hints, not provider model overrides.
4. Collect evidence and exact changed paths. Follow the returned artifact schema. Evidence objects have kind and detail; commands also require command and exit_code, files require path, and external sources require locator. Write the result JSON in the run's excluded session workspace, not product source. Submit `run complete RUN NODE --token TOKEN --result FILE`. Use `pass` for a successfully performed ordinary investigation (its finding may be negative), `done` for a terminal assessment that correctly states its outcome, `retry` for bounded repeat/retry, `blocked` for missing prerequisites, and `fail` for failure. Non-success requires a reason. Do not convert a failed review into a pass. Never include secrets in artifacts.
5. Continue from `run ready` until completed, partial, inconclusive, blocked, failed, exhausted or cancelled. Use `run status` and `run evaluate` for factual progress. To switch, pause and drain actual workers. If interrupted, stop the worker first and use `run release` with its token, reason and `--worker-stopped`. Before resuming revalidate previous evidence; use --selective for conservative scope-based invalidation or --restart for a full rerun if the repository changed. For bounded expansion, pause and drain, inspect the source list and child workflow, use run expand, then inspect and resume. Never release a live worker's reservation.
6. When findings invalidate the remaining workflow, pause and drain, edit a copy of the run's `definition` (use `run status`), then `run revise RUN --definition FILE --reason REASON` with `--reopen NODE` for invalidated work. Review retained/reset/removed nodes, then `run resume RUN --revalidated` after checking evidence. Do not remove accepted goals, broaden authority or alter original inputs. A rejected review must lead to revised planning, not an achieved gate. A partial result with feasible authorised material work calls for revision and continued execution; do not end the user turn simply to announce what you will do next.
7. Return the evidence-backed result and any blockers. Reuse the retained workflow when suitable. Do not automatically promote discovered templates or learning candidates. If the native execution capability is unavailable, report it and redesign only within the user's authority.

# Boundaries

The runner schedules and validates reported results; it cannot itself spawn native Codex agents, authenticate agent identities, prove semantic correctness or prevent system writes. Enforce sandbox and repository safety independently. A result contract is not permission to modify unrelated files.

## Execution contracts

- Load the primary method first; supporting methods and review lenses are complementary, not separate implicit tasks. Independent reasoning must be represented by separate claims.
- The claim provides `acceptance_criteria` and `available_evidence` for gates. Return exactly those criterion IDs, with `status` and `evidence_refs` (e.g. `validate:1` or the current gate's `done:1`). A required criterion cannot be waived; `remaining` is unresolved required work. Optional work belongs in `remaining_optional`. Use `partial` or `inconclusive` where appropriate; do not claim achievement.
- A negative investigation is a valid observation; report failed checks as failed. A rejected review should request a bounded retry or report the finding explicitly; do not proceed with dependent implementation.
- Use `scratch_path` for diagnostics, generated tests, isolated trials and temporary outputs when provided. Never write into another claim's scratch area or runner state. Product paths remain governed by explicit write authority.
- Inspect `workflow conflicts` with concrete inputs before scheduling custom parallel writers. The standard experiment arms use claim-local scratch, not shared product writes.
- If a stale-evidence event is raised, pause/drain and selectively resume before making any acceptance claim.

## Current stabilisation rules

- Read the gate's `verification_checks`. For a bound check, return its actual `id`, `criterion`, `status` and `evidence_refs` in the test/validation artifact, then cite the check's evidence at the gate. A failed or historical check cannot be replaced by an unrelated observation. Do not rewrite goal criteria on recovery.
- A `wait` action means another claim may hold a resource; do not start competing work. A `blocked` action requires explicit resolution. Reassess a blocked terminal gate after the prerequisite is resolved.
- Accepted scratch contents are sealed by hashes; leave them unchanged through completion and recovery. Use a fresh claim scratch area for new work. Do not treat hashes as isolation of concurrently active workers; use actual platform isolation for independent trials.
- For the standard RSI workflow return the same protocol metric in post-apply validation as `measurements: [{metric, value}]` with actual evidence and regression checks. `rsi_state` records original and best measured values; a rejected trial cannot claim achieved improvement. If an applied trial fails validation, report the failure and seek scoped recovery rather than continuing against the degraded product.
