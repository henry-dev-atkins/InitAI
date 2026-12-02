---
name: spec-edit
description: Use only when the prompt contains [SPEC.EDIT_REQUIRED] or [SPEC EDIT REQUIRED]. Plan, review, and apply a minimal edit to .codex/ai_space/SPEC.md, then review downstream consequences.
---

## Invocation boundary

A caller must supply explicit human spec-edit authority. The review procedures below are lenses for this one edit; return the edited specification and consequences, without initiating a new workflow.

# [SPEC.EDIT_REQUIRED] / [SPEC EDIT REQUIRED]

The spec may be edited only if `[SPEC.EDIT_REQUIRED]` or `[SPEC EDIT REQUIRED]` is present in the prompt.

Workflow:

1. Confirm the spec-edit trigger is present.
2. Classify as `SPEC.EDIT` using `[WORK_TYPE]`.
3. Plan the edit.
4. Run `[PLAN.REVIEW]`.
5. Run `[SPEC.REVIEW]` of the proposed plan.
6. Apply the smallest spec edit.
7. Review downstream consequences.
8. Update TODOs/plans if the target changed.

Do not use spec edits to evade implementation work.
