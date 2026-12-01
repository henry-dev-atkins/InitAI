---
name: experiment-design
description: Define hypotheses, control, metrics, comparison criteria, confounders, stopping conditions and an evidence capture plan.
---

# Objective

Define hypotheses, control, metrics, comparison criteria, confounders, stopping conditions and an evidence capture plan.

# Inputs

The caller supplies the objective and relevant context, constraints and prior evidence. If essential inputs are missing, report what is missing.

# Output

Return the requested experiment plan with supporting evidence, limitations and an explicit outcome. Do not assume a session or workflow exists.

# Boundaries

Read-only by default; use only checks permitted by the caller. Do not start unrelated stages, expand permissions or declare global completion. Return control to the caller.
