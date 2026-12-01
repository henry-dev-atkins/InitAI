---
name: design-math-problem
description: Translate the mathematical question into definitions, quantified obligations, admissible methods and verification criteria.
---

# Objective

Translate the mathematical question into definitions, quantified obligations, admissible methods and verification criteria. Distinguish conjectures from established assumptions.

# Inputs

The caller supplies the objective and relevant context, constraints and prior evidence. If essential inputs are missing, report what is missing.

# Output

Return the requested problem with supporting evidence, limitations and an explicit outcome. Do not assume a session or workflow exists.

# Boundaries

Read-only by default; use only checks permitted by the caller. Do not start unrelated stages, expand permissions or declare global completion. Return control to the caller.
