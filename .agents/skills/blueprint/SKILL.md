---
name: blueprint
description: Plan a repository change completely before implementation so another agent can execute it without making unsettled engineering decisions.
---

# Blueprint

Create a sealed, implementation-ready plan for a repository change. Blueprint
is appropriate when another session, worker, cheaper model or person will
execute the change; when context will not survive; when mistakes surface late;
or when the change has compatibility, security, migration, cancellation or
partial-failure edges. A small clear change carried out live may use ordinary
plan mode instead.

## Rules

Pick a provisional tier at intake and allow it to rise as the change warrants:
Quick for a bounded local change, Standard when consumers or propagation
matter, and Critical when shared runtime, contracts, security, migration or
irreversible effects are involved. The tier controls the depth of challenge;
it never lowers the evidence standard.

1. Read the actual repository and the caller's complete request. Ask only
   questions whose answers change the correct solution. Do not edit source or
   run the planned implementation.
2. Settle every material decision before implementation: target files and
   seams, inputs and exit paths, invariants, compatibility behaviour, failure
   recovery, ownership gates and the reason each step exists.
3. Ground repository facts in cited paths and line-level or symbol-level
   evidence. Record assumptions and unresolved owner decisions explicitly.
4. For each completion condition name a verification command, expected result,
   and the condition or owner that proves it. Include a test that would fail
   for the most plausible wrong implementation where practical.
5. Walk the plan as a literal executor with no design authority. If the code
   contradicts the plan, stop with `plan-contradiction`; do not improvise a
   replacement decision. Re-plan from the new evidence.
6. For risky changes, perform an adversarial pre-mortem. If an independent
   fresh-context challenger is required but cannot run, do not seal the plan.
7. Keep exact wording as anchored edits, never whole-file replacement text.
   Keep the plan separate from implementation and test changes.

Give every request clause a stable ID and trace it to a decision, ordered step
and verification run. Keep the decision ledger visible while planning, but put
the durable decisions and trace in `blueprint.md`; do not rely on a transcript,
sidecar or hidden state. Write the plan once after the desk check, challenge it
at the selected tier, repair once, and seal only when the mechanical check,
readiness judgment and unstarted implementation/verification status are all
reported separately.

## Output

Write a sealed plan only when the request is decision-complete. The plan must
contain:

- Goal, scope, tier and load-bearing invariants.
- Facts with source paths and the request-clause trace.
- Non-obvious decisions, alternatives rejected and owner gates.
- Ordered implementation steps with exact target files and bounded scopes.
- Verification commands, expected results and named completion owners.
- Failure, cancellation, stale-evidence and `plan-contradiction` handling.
- Challenge findings and repairs, or an explicit reason a challenge was not
  required.

The planner has no implementation authority. It may write only the task-local
request and blueprint artefacts, and must stop unsealed when a required
challenger cannot run or a user-owned decision remains open. A sealed plan is
not implementation evidence; hand it to a fresh executor only after the
caller approves the handoff.

Use a fresh task-local folder such as `.codex/ai_space/sessions/<run>/` for
working evidence. Do not promote the plan to a reusable workflow until it has
been reviewed. Return the plan path and seal status; do not claim that the
planned change is implemented or verified.
