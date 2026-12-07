---
name: session-compact
description: Compact a long .codex/ai_space session by preserving accepted plans/reviews and replacing noisy transient notes with one short current-state summary.
---

## Invocation boundary

For graph runs, preserve the compiled graph, claims, results, inputs, history and blockers. Use `python initai.py run status` to recover state. 

# [SESSION.COMPACT]

Keep:

- latest misalignment list;
- current workstream list;
- accepted/rejected plan history needed to avoid repetition;
- implementation reviews;
- unresolved blockers and reusable learnings.

Move superseded control notes to repository-root `pending-human-disposal/`. Do not alter `.codex/ai_space/SPEC.md` or product source.

The compacted state must still make the next operation in the simple orchestrator loop obvious.
