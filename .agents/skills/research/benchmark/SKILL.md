---
name: benchmark
description: Define and record a repeatable baseline with units, environment, representative inputs and measurement limitations.
---

# Method

Define workload, metric, units, hardware/environment and acceptance target before measuring. Use a representative workload and identical conditions for comparisons; separate setup, warm-up and measured intervals. Repeat sufficiently to estimate variability; report sample count, distribution/summary and outliers without silently discarding them. Record resource use and correctness invariants. Identify confounders such as cache state, seed, parallel load and measurement overhead. If only one measurement is feasible, mark uncertainty. Return baseline measurements, procedure, conditions and limitations; do not infer improvement without a comparable candidate.

## Invocation boundary

Use caller-provided objective, evidence and authority. Return the named result to the caller. Do not choose the next workflow stage or expand permissions. Report missing prerequisites explicitly.
