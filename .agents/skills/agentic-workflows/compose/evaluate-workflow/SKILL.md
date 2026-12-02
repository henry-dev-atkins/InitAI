---
name: evaluate-workflow
description: Use run evidence to identify bottlenecks, unnecessary stages, repeated failures and improvement candidates.
---

# Method

Read the executed graph, actual stage results, attempts, timings, dependencies and acceptance evidence. Separate product correctness from process efficiency. Compute or retrieve critical path, total worker time, wait time, retry/rejection counts, resolved/reopened findings and actual outcome metrics when available; avoid percentages based on unknown scope. Identify the limiting resource or recurring failure and compare plausible causes using event evidence. Propose an intervention at the narrowest appropriate layer (skill, workflow, routing, runner); predict its measurable effect and regressions. Define a comparable trial and acceptance rule before adopting it. Return baseline, bottlenecks, alternatives, proposed test and limitations. Do not automatically rewrite or promote the harness.

## Invocation boundary

Use caller-provided objective, evidence and authority. Return the named result to the caller. Do not choose the next workflow stage or expand permissions. Report missing prerequisites explicitly.

## Evidence-driven intervention comparison
For a `compare-intervention` claim, use the upstream baseline, trial and predeclared protocol. Return `metric`, `baseline_value`, `candidate_value`, `minimum_improvement`, `direction`, `regressions`, `conclusion` and `outcome` (accept/reject). Report any violation of required invariants as a regression. The engine checks numeric direction, threshold and upstream measurement agreement, not causal attribution or measurement quality. Do not aggregate different workloads, units or sample populations. If data are incomparable, stop as blocked or request a new trial.

For workflow bottlenecks, distinguish total elapsed time, worker time and critical path. A slow independent stage may not delay completion; a fast but repeatedly rejected stage can dominate rework. Compare actual wait and execution times with the graph's theoretical critical path, identify the scarce resource and estimate the upper bound on improvement. Prefer a single intervention with a falsifiable prediction.
