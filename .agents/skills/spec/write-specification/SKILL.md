---
name: write-specification
description: Translate accepted requirements into a coherent specification.
---

# Method

Discover user intent with $requirements-discovery. Separate normative behaviour from design choices and nonbinding examples. Define domain terminology, inputs, outputs, normal and exceptional behaviour, state transitions, invariants, interfaces and acceptance examples. For each requirement ask whether an independent reviewer could distinguish a compliant implementation from a plausible noncompliant one. Resolve contradictions with explicit authority; record open decisions rather than silently resolving them. Trace existing spec sections before editing, preserve unrelated requirements and avoid specifying incidental implementation details. Return the specification, acceptance conditions and unresolved decisions. Modify the authoritative file only with explicit authority.

## Invocation boundary

Use caller-provided objective, evidence and authority. Return the named result to the caller. Do not choose the next workflow stage or expand permissions. Report missing prerequisites explicitly.
