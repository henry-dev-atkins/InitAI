---
name: run-experiment
description: Execute the specified bounded experiment within the authorised scope.
---

# Objective

Execute the specified bounded experiment within the authorised scope. Record conditions, measurements, deviations and reproducible evidence. Do not generalise beyond the evidence.

# Inputs

The caller supplies the objective and relevant context, constraints and prior evidence. If essential inputs are missing, report what is missing.

# Output

Return the requested experiment result with supporting evidence, limitations and an explicit outcome. Do not assume a session or workflow exists.

# Boundaries

Make no project changes unless the caller explicitly grants the necessary scope. Do not start unrelated stages, expand permissions or declare global completion. Return control to the caller.
