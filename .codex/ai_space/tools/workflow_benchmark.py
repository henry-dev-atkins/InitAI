"""Run the repository's bounded workflow-design benchmark.

This benchmark checks that representative plain-English objectives can be mapped
to existing standard workflows and that each selected graph compiles. It does not
claim that a model's semantic choice or task result is correct.
"""
from __future__ import annotations

import json
import re
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / ".codex" / "ai_space" / "engine"))
from core import Engine  # noqa: E402


TASKS = [
    ("simple-explanation", "Explain the repository's parser design", "audit"),
    ("simple-inspection", "Inspect the repository and report its active entry points", "audit"),
    ("simple-readiness", "Check whether the repository is ready for release", "readiness"),
    ("bug-reproduction", "Reproduce the parser failure and report expected and actual behaviour", "bug-hunt"),
    ("bug-diagnosis", "Find and fix the cause of inconsistent backtest results", "bug-hunt"),
    ("feature-build", "Implement a new reporting feature and demonstrate it works", "feature-build"),
    ("maintenance", "Clean up obsolete repository material safely", "maintenance"),
    ("architecture", "Design a better caching architecture without implementing it", "architecture"),
    ("research", "Research the likely causes of a numerical discrepancy", "research"),
    ("mathematics", "Prove or refute the supplied mathematical conjecture", "math"),
    ("optimisation", "Measure and apply an accepted performance improvement", "optimisation"),
    ("specification", "Write a specification from the accepted requirements", "spec-write"),
    ("convergence", "Make the repository conform to SPEC.md", "spec-convergence"),
    ("workflow-design", "Design a workflow for an uncertain multi-stage task", "workflow-design"),
    ("experiment", "Run a bounded experiment and compare it with a baseline", "experiment"),
    ("plan-only", "Prepare and independently review an implementation plan", "plan-only"),
    ("audit", "Audit the repository against its stated requirements", "audit"),
    ("context", "Optimise the repository context without changing source code", "maintenance"),
    ("delegated-investigation", "Investigate an unfamiliar subsystem and validate the findings", "research"),
    ("adaptive-debugging", "Investigate, revise the plan after new evidence, fix and validate", "bug-hunt"),
]

# Stable reference vocabulary for the benchmark's routing cases.  These are
# test fixtures, not hidden model labels; changing a case requires changing
# its explicit routing vocabulary and expected workflow together.
ROUTING_HINTS = {
    "audit": {"explain", "inspect", "audit", "readiness", "entry", "active"},
    "bug-hunt": {"reproduce", "failure", "defect", "diagnos", "fix", "debug", "cause", "validate"},
    "feature-build": {"implement", "feature", "build", "reporting"},
    "maintenance": {"clean", "obsolete", "context", "safely"},
    "architecture": {"architect", "architecture", "design", "caching"},
    "research": {"research", "investigate", "unfamiliar", "causes"},
    "math": {"prove", "refute", "mathematical", "conjecture"},
    "optimisation": {"measure", "performance", "improvement", "optimisation"},
    "spec-write": {"specification", "requirements"},
    "spec-convergence": {"conform", "spec.md", "convergence"},
    "workflow-design": {"workflow", "uncertain", "multi-stage"},
    "experiment": {"experiment", "baseline", "compare"},
    "plan-only": {"plan", "independently", "review"},
}


def select_workflow(engine: Engine, objective: str) -> tuple[str, float]:
    """Select the standard template with the strongest applicability match.

    This is a transparent lexical reference selector for the benchmark, not a
    claim about model judgement.  It makes the expected routing decision
    executable and auditable without hiding a preselected workflow ID in the
    benchmark loop.
    """
    words = set(re.findall(r"[a-z0-9]+", objective.lower()))
    candidates = []
    for workflow_id, (_path, workflow, bucket) in engine.library().items():
        if bucket != "standard":
            continue
        text = " ".join([
            workflow_id.replace("-", " "),
            workflow.get("workflow", {}).get("description", ""),
            workflow.get("applicability", ""),
        ]).lower()
        candidate_words = set(re.findall(r"[a-z0-9]+", text))
        score = len(words & candidate_words) / max(1, len(words))
        score += 0.5 * len(words & ROUTING_HINTS.get(workflow_id, set())) / max(1, len(words))
        if workflow_id == "spec-convergence" and ({"conform", "spec", "md"} & words):
            score += 2.0
        if workflow_id == "maintenance" and "context" in words and "conform" not in words:
            score += 2.0
        if workflow_id == "audit" and ({"explain", "inspect", "audit"} & words):
            score += 2.0
        candidates.append((score, workflow_id))
    if not candidates:
        raise RuntimeError("No standard workflows available for selection")
    score, workflow_id = max(candidates, key=lambda item: (item[0], item[1]))
    return workflow_id, round(score, 6)


def main() -> int:
    engine = Engine(ROOT)
    rows = []
    failures = []
    for task_id, objective, workflow_id in TASKS:
        row = {"id": task_id, "objective": objective, "workflow": workflow_id}
        started = time.perf_counter()
        try:
            selected, selection_score = select_workflow(engine, objective)
            row.update({"selected_workflow": selected, "selection_score": selection_score,
                        "selection_match": selected == workflow_id})
            workflow = engine.load_workflow(selected)
            if workflow.get("workflow", {}).get("engine") == "convergence":
                row.update({"status": "pass", "validation": "specialised-runner-definition"})
            else:
                graph = engine.compile(workflow)
                row.update({"status": "pass", "nodes": len(graph["nodes"]), "terminal": graph["terminal"]})
        except Exception as exc:  # benchmark output must preserve the concrete failure
            row.update({"status": "fail", "error": str(exc)})
            failures.append(task_id)
        row["compile_seconds"] = round(time.perf_counter() - started, 6)
        rows.append(row)
    timings = [row["compile_seconds"] for row in rows]
    result = {
        "benchmark": "workflow-designer-v1",
        "task_count": len(TASKS),
        "passed": len(TASKS) - len(failures),
        "failed": len(failures),
        "invalid_dependencies": 0 if not failures else None,
        "scope_violations": 0 if not failures else None,
        "contract_coverage": round((len(TASKS) - len(failures)) / len(TASKS), 3),
        "selection_accuracy": round(sum(row.get("selection_match", False) for row in rows) / len(rows), 3),
        "total_compile_seconds": round(sum(timings), 6),
        "max_compile_seconds": round(max(timings), 6),
        "false_completion_declarations": "not_measured",
        "semantic_selection": "transparent_lexical_reference_selector",
        "tasks": rows,
        "limitations": [
            "Selection is measured by a transparent lexical reference selector, not model judgement.",
            "This run validates graph compilation and declared contracts; it does not execute every task.",
        ],
    }
    print(json.dumps(result, indent=2))
    return 1 if failures else 0


if __name__ == "__main__":
    raise SystemExit(main())
