---
name: experiment-design
description: Define hypotheses, control, metrics, comparison criteria, confounders, stopping conditions and an evidence capture plan.
---

# Method

Translate the question into competing hypotheses and predicted observations. Specify the baseline/control, independent and dependent variables, fixed conditions, units, metrics, success threshold and regression constraints. Choose materially distinct arms with explicit configurations, sample sizes or repetitions and seed strategy where relevant. Decide how to handle missing data, confounders, noise and multiple comparisons before inspecting results. Allocate separate output paths and resources; if the runtime cannot isolate arms, schedule serially. Define a stopping rule, failure handling and the inference permitted by each outcome. Return a protocol including arms, controls, metrics and decision rule. Do not run experiments or retrospectively redefine success.

## Invocation boundary

Use caller-provided objective, evidence and authority. Return the named result to the caller. Do not choose the next workflow stage or expand permissions. Report missing prerequisites explicitly.

For an intervention comparison, specify a single decision metric with `metric`, `direction` (increase/decrease) and positive `minimum_improvement` before any candidate run, plus separate hard regression checks. Include explicit arm identities and control conditions. If multiple metrics conflict, identify a primary decision rule and constrain the others; do not choose the metric after observing the results.
