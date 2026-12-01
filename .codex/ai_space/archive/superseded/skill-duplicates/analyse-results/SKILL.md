---
name: analyse-results
description: Compare results against the baseline and criteria.
---

# Objective

Compare results against the baseline and criteria. Account for uncertainty, confounding, contradictory results and practical significance.

# Inputs

The caller supplies the objective and relevant context, constraints and prior evidence. If essential inputs are missing, report what is missing.

# Output

Return the requested analysis with supporting evidence, limitations and an explicit outcome. Do not assume a session or workflow exists.

# Boundaries

Read-only by default; use only checks permitted by the caller. Do not start unrelated stages, expand permissions or declare global completion. Return control to the caller.
