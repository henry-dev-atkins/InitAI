# Session Compaction Manifest

```yaml
session_compaction_id: SCXXX
session: session__YYYYMMDD_HHMMSS
status: DONE | BLOCKED
trigger:
  reason: versioned_plan_dirs_over_100 | session_over_10mb | post_spec_review_checkpoint | context_pressure
  measured_versioned_plan_dirs: 0
  measured_session_size_bytes: 0
session_capsule_path: .codex/ai_space/sessions/session__YYYYMMDD_HHMMSS/current_state_capsule.md
global_pointer_path: .codex/ai_space/current_state.md
authoritative_sources:
  - .codex/ai_space/sessions/session__YYYYMMDD_HHMMSS/session_board.md
  - .codex/ai_space/sessions/session__YYYYMMDD_HHMMSS/finding_register.json
  - .codex/ai_space/sessions/session__YYYYMMDD_HHMMSS/requirement_register.json
  - .codex/ai_space/sessions/session__YYYYMMDD_HHMMSS/workstream_register.md
  - .codex/ai_space/sessions/session__YYYYMMDD_HHMMSS/contract_register.json
  - .codex/ai_space/sessions/session__YYYYMMDD_HHMMSS/locks.md
archived_paths:
  - {path-or-none}
omitted_or_unread:
  - {path-or-none}
```
