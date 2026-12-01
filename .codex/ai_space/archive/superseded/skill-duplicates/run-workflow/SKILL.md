---
name: run-workflow
description: Execute a validated InitAI workflow using actual local or delegated workers and evidence-backed stage results.
---

# Objective

Execute the caller's selected workflow. Return the requested outcome, evidence and any unresolved blockers. No workflow is required for simple direct skill use.

# Inputs

Selected workflow ID or repository-relative definition, concrete task inputs, accepted write scopes, available native agents, and user objective.

# Procedure

1. Inspect and validate the selected definition; for nontrivial work show its generated diagram. For `spec-convergence`, use the existing `$orchestrator` and `.agents/workflow/run.py` contract. Never substitute a weaker completion gate. Drain active claims before switching engines and invalidate stale convergence evidence before resuming after outside edits.
2. For graph workflows run `python initai.py run start WORKFLOW --objective "..."` with `--inputs` for further parameters and one `--write-scope PATH` for each authorised write root. Only use `--spec-edit-authorised` after explicit user authorisation. Do not widen scope to satisfy a template.
3. Use `run ready RUN` and `run claim RUN NODE --worker ACTUAL_ID`. Respect global resource reservations. Open the returned skill and persona paths and perform only the claimed objective with resolved inputs. Run local stages yourself. For delegated stages use the native platform to spawn the selected persona with its assigned skills, actual scopes and input packet; wait for the real result. Never fabricate a worker or claim independent review without actual separation. Use unique identifiers for actual instances. Routing profiles are hints, not provider model overrides.
4. Collect evidence and exact changed paths. Write the result JSON in the run's excluded session workspace, not product source. Submit `run complete RUN NODE --token TOKEN --result FILE`. Use `pass` for a successful ordinary node, `done` only when the gate's acceptance evidence is satisfied, `retry` for bounded repeat/retry, `blocked` for missing prerequisites, and `fail` for failure. Non-success requires a reason. Do not convert a failed review into a pass. Never include secrets in artifacts.
5. Continue from `run ready` until completed, blocked, failed, exhausted or cancelled. Use `run status` and `run evaluate` for factual progress. To switch, pause and drain actual workers. If interrupted, stop the worker first and use `run release` with its token, reason and `--worker-stopped`. Before resuming revalidate previous evidence; restart the graph if the repository changed. Never release a live worker's reservation.
6. Return the evidence-backed result and any blockers. Reuse the retained workflow when suitable. Do not automatically promote discovered templates or learning candidates. If the native execution capability is unavailable, report it and redesign only within the user's authority.

# Boundaries

The runner schedules and validates reported results; it cannot itself spawn native Codex agents, authenticate agent identities, prove semantic correctness or prevent system writes. Enforce sandbox and repository safety independently. A result contract is not permission to modify unrelated files.
