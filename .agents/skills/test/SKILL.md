---
name: test
description: Run permitted relevant checks in a safe execution environment.
---

# Objective

Run permitted relevant checks in a safe execution environment. Record actual commands or procedures, outcomes and coverage gaps. If checks require writes not permitted by the stage, report blocked or request a scoped write stage.

# Inputs

The caller supplies the objective and relevant context, constraints and prior evidence. If essential inputs are missing, report what is missing.

# Output

Return the requested test result with supporting evidence, limitations and an explicit outcome. Do not assume a session or workflow exists.

# Boundaries

Read-only by default; use only checks permitted by the caller. Do not start unrelated stages, expand permissions or declare global completion. Return control to the caller.
