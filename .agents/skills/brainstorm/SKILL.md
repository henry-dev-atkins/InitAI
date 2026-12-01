---
name: brainstorm
description: Generate genuinely distinct plausible approaches, including alternatives to the current framing.
---

# Objective

Generate genuinely distinct plausible approaches, including alternatives to the current framing. Compare assumptions, trade-offs and tests without prematurely implementing.

# Inputs

The caller supplies the objective and relevant context, constraints and prior evidence. If essential inputs are missing, report what is missing.

# Output

Return the requested alternatives with supporting evidence, limitations and an explicit outcome. Do not assume a session or workflow exists.

# Boundaries

Read-only by default; use only checks permitted by the caller. Do not start unrelated stages, expand permissions or declare global completion. Return control to the caller.
