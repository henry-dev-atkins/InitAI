---
name: synthesise
description: Combine supplied findings, preserve disagreements, resolve duplicates and give a concise evidence-backed answer with uncertainty.
---

# Objective

Combine supplied findings, preserve disagreements, resolve duplicates and give a concise evidence-backed answer with uncertainty.

# Inputs

The caller supplies the objective and relevant context, constraints and prior evidence. If essential inputs are missing, report what is missing.

# Output

Return the requested synthesis with supporting evidence, limitations and an explicit outcome. Do not assume a session or workflow exists.

# Boundaries

Read-only by default; use only checks permitted by the caller. Do not start unrelated stages, expand permissions or declare global completion. Return control to the caller.
