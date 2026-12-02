---
name: session-end
description: End an orchestration session with a short handover containing the current outer-loop state and unresolved work.
---

## Invocation boundary

Accept a specific run or session and report its state. For graph runs use `python initai.py run status` and `run evaluate`. Do not require a learning or silently cancel active claims.

# [SESSION.END]

Update relevant docs, TODOs, progress and write a detailed handover note for full reproducibility.
When the session creates or updates TODO entries, use the required TODO headings and checkbox format.
Keep blocking work before ready work.
Keep deferred work separate.
Do not copy the full retro or handover into TODO.md.

Include:

- what changed
- why
- exact commands run
- results
- current state
- work types completed
- agents/workers used, if orchestrated
- checkout state and final commit, if any
- validation status
- open issues and next steps
