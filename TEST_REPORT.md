# V5 verification report

Linux, Python 3.13; disposable repository fixtures. These are mechanical and scenario-level tests, not native Codex benchmarks.

| Suite | Result |
|---|---:|
| Graph engine, including 13 added V5 regression/scenario tests | 61 passed |
| Maintenance | 8 passed |
| Planning contracts | 3 passed |
| Progress reporting | 4 passed |
| Tools | 9 passed |
| Hooks | 10 passed |
| Safety rules | 2 passed |
| Original convergence DAG/executor contracts | 9 passed |
| Original convergence behavioural suite | 19 passed, 1 skipped |
| Specialised workflow configuration check | Passed |

**Total: 122 passing individual tests, 1 skipped.** The legacy suite was first run sequentially with a 240-second time limit; 12 behavioural cases and all 9 contract cases finished. The eight remaining cases were then run independently in disposable fixtures: seven passed and one skipped because the historical archive scripts were absent from the original supplied ZIP. No unfinished case is counted as passing. The final graph suite was rerun after the skill amendments (61 tests passed).

V5 adds real Python subprocess checks against a failing and repaired disposable product fixture, plus checks for immutable criteria, blocked gate recovery, branch typo rejection, scratch evidence sealing, reusable procedure retention, spec authority preflight, RSI rejection and best-state tracking, resource waits and historical verification. Other result packets remain synthetic where appropriate; the runner does not authenticate worker claims or execute arbitrary reported commands.

## Reproduce

Use a disposable Git checkout. From the repository root:

```sh
python -c "from pathlib import Path; Path('temp').mkdir(exist_ok=True)"
python -m unittest discover -s .codex/ai_space/tests -v
python -m unittest discover -s .agents/workflow/tests -v
python initai.py workflow validate spec-convergence
```

The remaining suites are located under `.agents/skills/maintain/tests`, `.agents/skills/planning/tests`, `.agents/skills/session/progress-report/tests`, `.codex/ai_space/tools/tests`, `.codex/hooks/tests`, `.codex/rules/tests`. Run each using `python -m unittest discover -s PATH -v`.

## Not verified

Native Codex discovery/dispatch, Windows execution, live worker isolation, actual agent effectiveness and skill ablations. GitHub issue sources were inaccessible (see ISSUE_SOURCE_STATUS.md). The release is not a claim of perfect or production-certified execution.
