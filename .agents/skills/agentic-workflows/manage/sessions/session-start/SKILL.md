---
name: session-start
description: Start one lightweight orchestration session and create only the minimal durable files needed to resume the simple convergence loop.
---

## Invocation boundary

For a graph run, use `python initai.py run start` after workflow selection. Return the run ID and context to the caller. The layout below is only for specialised spec-convergence sessions.

# [SESSION.START]

Teach back the project, philosophy, goals and idea.

Then note:

- current spec stage
- recent progress
- last steps
- current blockers
- next steps
- likely work types for today's work
- whether `[TEAM]` / `$orchestrator` is appropriate

Store session work under `$workflow-structure`.

```text
.codex/ai_space/sessions/session__YYYYMMDD_HHMMSS/
  misalignments.md
  workstreams.md
  selected_workstreams.md
  plans/
  plan_reviews/
  implementation_reviews/
```

Record the human objective and the current spec path. Do not create empty registers, manifests, queues, contract databases, evidence ledgers, or other control files unless the task independently needs them.

Return the session context to the caller. Invoke `$orchestrator` only if the caller requested convergence execution.
