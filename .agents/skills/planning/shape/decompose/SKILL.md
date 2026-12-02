---
name: decompose
description: Identify independently verifiable work units, prerequisites, integration points and possible conflicts.
---

# Method

Use $outcome-decomposition for the full decomposition method. Start from externally observable outcomes and trace shared dependencies. Split by independently testable slices, not files or arbitrary line counts. For each workstream specify deliverable, authority, read/write boundaries, dependencies, invariants and proof of completion. Draw the dependency graph; merge work that shares an inseparable interface or migration. Check omitted requirements, duplicate ownership, conflicting writes and integration risk. Return workstreams with stable IDs and acceptance conditions. Do not invent future workstreams solely for potential improvements.

## Invocation boundary

Use caller-provided objective, evidence and authority. Return the named result to the caller. Do not choose the next workflow stage or expand permissions. Report missing prerequisites explicitly.
