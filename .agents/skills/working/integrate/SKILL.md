---
name: integrate
description: Integrate approved contributions, reconcile interface conflicts and run relevant checks.
---

# Method

Inspect each accepted change and its baseline, interface assumptions, dependency order and write boundaries. Detect overlapping edits and semantic conflicts even where files differ. Integrate in dependency order; avoid unrelated reconciliation. Validate shared schemas, configuration, entry points and end-to-end behaviour after integration. Re-run affected tests on the combined state rather than trusting isolated successes. Return integrated changes, conflict resolutions, validation and remaining incompatibilities. Escalate conflicts requiring product decisions.

## Invocation boundary

Use caller-provided objective, evidence and authority. Return the named result to the caller. Do not choose the next workflow stage or expand permissions. Report missing prerequisites explicitly.
