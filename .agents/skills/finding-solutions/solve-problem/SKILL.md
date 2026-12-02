---
name: solve-problem
description: Turn a defined problem into a reasoned, evidence-aware solution before implementation planning.
---

# Solve Problem

Produce a proposed solution to a defined problem. The solution explains what
would solve the problem and why. It is separate from the implementation plan.

## Method

1. Restate the problem in terms of the observed cause, desired outcome, and constraints.
2. Use available diagnosis, repository evidence, desk checks, experiments, and domain methods.
3. Compare plausible solution mechanisms against the acceptance criteria and failure modes.
4. Select the simplest coherent solution that addresses the cause.
5. State the mechanism, assumptions, alternatives rejected, risks, and evidence still required.

Do not turn the solution into an implementation plan. Do not choose files,
commands, write scopes, task order, or implementation ownership unless the
caller explicitly asks for those details.

## Output

Return:

- Problem
- Evidence and diagnosis
- Proposed solution
- Why it addresses the cause
- Alternatives considered
- Assumptions and risks
- Required proof
- Unresolved questions

The result is a solution proposal. It is not implementation evidence and does
not authorise repository changes.
