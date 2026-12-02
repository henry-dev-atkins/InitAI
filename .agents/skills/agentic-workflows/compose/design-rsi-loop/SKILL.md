---
name: design-rsi-loop
description: Design a bounded, measurable recursive improvement loop.
---

# Method

Identify the target and immutable requirements. Measure a baseline on representative tasks. Identify bottlenecks from logs and evidence, separating slow stages from stages that cause downstream rework. Design at least two interventions with explicit stage inputs/outputs, hypotheses, expected improvement, resource budget and verification. Compare whole-loop cost, critical path, error correlation and rollback risk. Choose the smallest promising intervention. Specify a graph with measurement, diagnosis, design, trial and independent evaluation. Keep conditions fixed for comparison; retain only measured improvements that preserve invariants. Stop at target, budget, plateau or unavailable evidence. Return proposed graph, metrics, monitoring signals, rollback criteria and the condition that triggers redesign. Do not automatically edit the harness.

## Experimental decision protocol
Separate the artifact being improved from the workflow that improves it. For each candidate, identify the causal bottleneck, the change, the comparison workload, a negative control where practical, the metric and minimum meaningful change. Keep correctness and safety invariants as hard constraints. Establish a representative baseline before intervention; repeated measurements should distinguish noise from improvement. Compare at least two plausible approaches and identify the cheapest test that would disprove each.

Run interventions on isolated scratch copies. Preserve the original and record exactly what must be applied if a candidate is accepted. Do not make exploratory changes to the live artifact. In the standard RSI graph, protocol metrics are objects with `metric`, `direction` (increase/decrease) and positive `minimum_improvement`. Baseline and trial measurements include matching `metric`, `value`, units and conditions. The comparison consumes recorded values, rejects regressions, and only the accept branch permits durable changes. Independently check the applied intervention. If this check fails, do not report success; propose an explicitly authorised recovery of the affected changes, preserving unrelated user work.

A new iteration should use the best accepted state, not the last attempted intervention. Compare its measured improvement against the original and last accepted baseline. Stop if the requested threshold is met, remaining work is optional, further experiments lack discriminating value, or the budget is exhausted. Report partial or inconclusive rather than inventing a gain.

In the standard graph, validation returns one finite measured value for the protocol metric plus regression checks. A trial result alone does not advance `rsi_state.best_value`; only independently measured post-apply improvement does. Repeated trials must retain the metric, direction and threshold and reconcile baseline drift before repeating. Failed applied interventions require explicitly authorised recovery; the runner does not automatically revert product files.
