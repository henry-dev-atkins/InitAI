---
name: validate
description: Check actual outcomes against acceptance criteria using concrete evidence.
---

# Objective

Check actual outcomes against acceptance criteria using concrete evidence. Identify missing or failed checks. Do not treat assertions as validation.

# Inputs

The caller supplies the objective and relevant context, constraints and prior evidence. If essential inputs are missing, report what is missing.

# Output

Return the requested validation with supporting evidence, limitations and an explicit outcome. Do not assume a session or workflow exists.

# Boundaries

Read-only by default; use only checks permitted by the caller. Do not start unrelated stages, expand permissions or declare global completion. Return control to the caller.
