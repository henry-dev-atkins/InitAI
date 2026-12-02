# Validation matrix

This matrix indexes current evidence. A `PASS` row names an executable check;
an authorized `DEFERRED_NON_BLOCKING` row is outside the current local gate.

| Area | Status | Direct evidence |
|---|---|---|
| Active skill registry | PASS | `python initai.py registry`; 108 unique active skill names and 19 agents. |
| Engine and repository tests | PASS | `python -m unittest discover -s .codex/ai_space/tests -p 'test_*.py'`; 68 tests passed. |
| Workflow tests | PASS | `python -m unittest discover -s .agents/workflow/tests -p 'test_*.py'`; 29 passed, 1 skipped. |
| Workflow-designer benchmark | PASS | `.codex/ai_space/tools/workflow_benchmark.py`; 20/20, selection reference accuracy 1.0, contract coverage 1.0. |
| Imported-source hashes | PASS | `SOURCE_PROVENANCE.json` case-insensitive SHA-256 audit; `provenance=pass`. |
| Delegated graph worker | PASS | Run `run-d62ae7f8609f`, worker `delegated-live-audit-3`, registry command evidence and completed node. |
| Independent review | PASS | Separate read-only delegated audit recorded in `.codex/ai_space/pending-human-disposal/evidence/`. |
| Native Codex execution | DEFERRED_NON_BLOCKING | User-authorised scope decision: native transport is unavailable in this environment after hosted and local-provider checks; retain the failed attempts as evidence and do not treat this gate as a local implementation blocker. |
| Required #15/#16 wording and behavior | PASS | Authoritative issue bodies were recovered; required deliverables, math contract gates, findings-led workflow, evidence-gated statuses and deferred external gates are present, with direct phrase-coverage regression tests. A byte-for-byte comparison of alternative prompt variants is not required by the acceptance wording. |
| PR #23 external review state | DEFERRED_NON_BLOCKING | User-authorised scope decision: external PR transport is unavailable; direct browser/API/patch/diff and Git-ref attempts are retained as evidence. |
