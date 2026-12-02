---
name: learn
description: Use [LEARN] to classify evidence-backed agent workflow lessons and propose only transferable improvements.
---

# [LEARN]

Keep `.codex/ai_space/AI_LEARNINGS.md` clean. Do not directly modify it.

Accept a concrete observation and its evidence. Classify it as workflow learning, project knowledge, task finding, TODO, or no durable value. Prefer a change to the relevant skill, workflow, runner or policy. Ordinary agents return a candidate or submit it using the learning proposal command when a graph run exists. Human approval is required for promotion. See `$propose-learning` and the engine README.

- Update `.codex/ai_space/TODO.md` only with concrete unresolved work.
- Use the required `Blocking`, `Ready` and `Deferred` sections.
- Write each item as a checkbox bullet with its action and current reason, dependency or evidence.
- Include the linked finding or workstream identifier when one exists.
- Do not append historical session prose.
- Do not use TODO/learnings updates as a substitute for completing requested implementation, proof, validation or spec-alignment work.
- For orchestrated work, record agent/team process lessons only when they change future behaviour.
- When work becomes process churn, consider `$retro` and return its evidence to the caller.

Project-specific discoveries belong in PROJECT_CONTEXT.md or the current session. No candidate is the default result. Return control to the caller.

## Completion failures

When conversation or workflow evidence suggests premature stopping, false completion or unnecessary continuation, apply `$completion-review`. Confirm the failure against the original task before proposing a learning. Finish outstanding authorised work first. Evaluate a targeted change against the original failure and regression tasks before promotion.
