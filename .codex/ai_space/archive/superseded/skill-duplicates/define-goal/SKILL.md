---
name: define-goal
description: Identify the requested outcome, constraints, deliverables, non-goals and measurable acceptance criteria.
---

# Objective

Identify the requested outcome, constraints, deliverables, non-goals and measurable acceptance criteria. Distinguish explicit requirements from assumptions. Return a compact acceptance contract.

# Inputs

The caller supplies the objective and relevant context, constraints and prior evidence. If essential inputs are missing, report what is missing.

# Output

Return the requested criteria with supporting evidence, limitations and an explicit outcome. Do not assume a session or workflow exists.

# Boundaries

Read-only by default; use only checks permitted by the caller. Do not start unrelated stages, expand permissions or declare global completion. Return control to the caller.
