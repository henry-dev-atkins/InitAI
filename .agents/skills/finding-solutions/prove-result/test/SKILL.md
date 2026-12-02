---
name: test
description: Run permitted relevant checks in a safe execution environment.
---

# Method

Use $comprehensive-testing to select tests by risk and affected behaviour. Establish what each check proves, including at least one negative or boundary case for changed contracts. Prefer existing executable tests and real integration paths; add tests only within authorised scope. Record actual command, exit status and relevant output, and distinguish failures, skips and unexecuted cases. Check whether the test could pass while the intended feature is broken; reject vacuous assertions. Return test results, coverage boundaries and regression findings.

## Invocation boundary

Use caller-provided objective, evidence and authority. Return the named result to the caller. Do not choose the next workflow stage or expand permissions. Report missing prerequisites explicitly.
