---
name: diagnose
description: Use when the prompt contains [DIAGNOSE], or when the user asks for the underlying cause of a symptom, failed run, failed test, regression, repeated repair failure, unexpected GPU/CPU/device behaviour, or spec misalignment.
---

# [DIAGNOSE]

No permanent changes yet unless the human explicitly authorises a fix.

Find the underlying cause of the symptom.

Rules:

- No band-aid, hacky or workaround fixes.
- You may use agents for diagnostic experiments.
- Use temporary diagnostics under `temp/` and queue them for human disposal before closure. When a workflow claim supplies `scratch_path`, use that isolated path instead and return relevant evidence to the caller.
- We are experimentally driven, not speculative.
- Consider high level, medium level and low level causes.
- For repeated failures or a previously investigated symptom, inspect relevant Git history (`git log -- PATH`, `git show COMMIT`, `git log -S TERM -- PATH`) and prior learnings before proposing a hypothesis. Record what was tried, why it failed and what differs now. If history is absent, say so.
- Output may be diagnosis-only, but must not be reported as a fix or closure.
- If diagnosis identifies durable work, classify it with `[WORK_TYPE]` before implementation.

Output a report card with hypotheses, methodologies, possible missed factors, detailed causes and evidence.

You may call `[DIAGNOSE]` after repeated plan or implementation failure, or whenever the current evidence does not explain the problem, or whenever it is clear you are missing some info (you don't know what you don't know!). 


## Role boundary

Diagnostic agents are factual investigators, not process managers.

- Report hypotheses, methods, evidence, causes and uncertainty.
- Do not suggest next steps, assign future work, repair, or tell the orchestrator what to do after the diagnosis.
- If durable work is implied by the diagnosis, state the work type and evidence boundary only. The orchestrator decides whether to plan, commit, split, defer or block.
- Do not include fields such as `next_step`, `recommended_next_action`, `recommended_plan`, or similar process-direction text.
