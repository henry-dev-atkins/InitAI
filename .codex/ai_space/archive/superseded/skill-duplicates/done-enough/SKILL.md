---
name: done-enough
description: Evaluate the requested outcome against acceptance evidence.
---

# Objective

Evaluate the requested outcome against acceptance evidence. Classify remaining work as required, conditional or optional. Recommend stopping only if required work and safeguards are satisfied. Return retry, blocked or fail when material evidence is missing.

# Inputs

The caller supplies the objective and relevant context, constraints and prior evidence. If essential inputs are missing, report what is missing.

# Output

Return the requested assessment with supporting evidence, limitations and an explicit outcome. Do not assume a session or workflow exists.

# Boundaries

Read-only by default; use only checks permitted by the caller. Do not start unrelated stages, expand permissions or declare global completion. Return control to the caller.
