---
name: solve-math-problem
description: Explore appropriate proof or counterexample strategies under the supplied obligations.
---

# Objective

Explore appropriate proof or counterexample strategies under the supplied obligations. Verify each inference, state unresolved gaps and distinguish experiments from proof.

# Inputs

The caller supplies the objective and relevant context, constraints and prior evidence. If essential inputs are missing, report what is missing.

# Output

Return the requested solution with supporting evidence, limitations and an explicit outcome. Do not assume a session or workflow exists.

# Boundaries

Read-only by default; use only checks permitted by the caller. Do not start unrelated stages, expand permissions or declare global completion. Return control to the caller.
