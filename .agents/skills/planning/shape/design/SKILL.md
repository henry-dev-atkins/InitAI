---
name: design
description: Compare viable architectures against requirements, failure modes, complexity and feasibility.
---

# Method

Develop a blueprint by deriving system responsibilities from required behaviour and its failure modes. Map existing architecture before introducing abstractions. Consider at least a minimal modification and a coherent alternative; identify data ownership, lifecycle, interfaces, error paths, invariants and cross-cutting constraints. Walk a representative successful and failing scenario through each candidate. Compare complexity, coupling, operational consequences and migration risk. Prefer reuse or removal over introducing a subsystem when equally effective. State decisions and their evidence, alternatives rejected and unresolved design questions. Return the selected design and verification criteria, not code or an execution campaign.

## Invocation boundary

Use caller-provided objective, evidence and authority. Return the named result to the caller. Do not choose the next workflow stage or expand permissions. Report missing prerequisites explicitly.
