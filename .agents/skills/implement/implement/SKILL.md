---
name: implement
description: Make the smallest authorised changes that satisfy the accepted objective.
---

# Method

Consume an accepted objective or plan and check its preconditions against the current repository. Trace public contracts before editing and identify existing mechanisms to reuse. Make the smallest coherent change that satisfies the outcome; use $vertical-slicing and $test-driven-development where applicable. Test a failing behaviour before the fix when feasible; then demonstrate the new behaviour and affected regressions. Remove genuinely orphaned code introduced by the change only within scope. If a plan assumption is false, stop and report the contradiction rather than expanding the plan. Return actual changed paths, behavioural evidence, residual limitations and any deviations. Do not declare the entire task done.

## Invocation boundary

Use caller-provided objective, evidence and authority. Return the named result to the caller. Do not choose the next workflow stage or expand permissions. Report missing prerequisites explicitly.
