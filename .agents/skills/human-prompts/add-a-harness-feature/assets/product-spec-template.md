# <Feature name> — proposed product specification

Status: <DRAFT | READY_FOR_PLANNING>
Scope and authority: <request, accepted decisions, repository and approved output scope>
Repository basis: <inspected checkout/snapshot and limitations>

This is a proposed feature specification. Use MUST for binding requirements, SHOULD for justified defaults and MAY for optional behaviour. Keep proposed implementation details and examples clearly labelled. Replace all applicable prompts below with substantive content; omit inapplicable sections with a short reason. Never deliver unfilled placeholders.

## 1. Product intent

Explain the original human problem, current behaviour, intended users, intended outcome and why this change is needed. Define the minimal successful product and the scope of the specification. State the primary invariant or central design principle.

## 2. Requirements, scope and non-goals

| ID | Requirement | Authority / source | Observable acceptance condition |
|---|---|---|---|
| R01 | ... | ... | ... |

Separate explicit requirements from proposed defaults and optional enhancements. Include functional and relevant nonfunctional requirements (correctness, performance, determinism, security, data integrity, usability, maintainability and operational limits). Do not add generic requirements without a task-specific reason. Preserve exclusions and required human decisions.

## 3. Current repository and evidence

Describe the observed architecture and actual call/data paths. Include the authoritative sources and relevant constraints.

| Existing path and symbol | Observed role / evidence | Relevance to feature | Limitation |
|---|---|---|---|

Separate static findings from tests actually run. Identify protected components and source gaps. Do not treat a proposal as current behaviour.

## 4. Architecture options and selection

Record the distinct options considered (or summarise the exploration if it is already a durable artefact). Use consistent IDs and compare against the same requirements. Explain mechanisms, workflows, trade-offs, failure modes, cost and differentiating evidence. Include baseline/minimal option and why it is or is not adequate. Record compatible combinations, selected options, rejected options, human or autonomous selection authority, and assumptions. Include no-change alternatives where viable.

## 5. Selected architecture

Explain components and responsibilities, their boundaries and why each exists. Show data and control flow, dependencies, ownership and how the design fits the existing system. A diagram is useful for substantial interactions. Name the canonical execution path and any independent authority boundary. Mark proposed components clearly.

## 6. Product behaviour and lifecycle

Specify invocation, inputs, outputs, defaults, optional behaviour, configuration, state transitions, success conditions, error handling and user-visible outcomes. State the relevant invariants. Explain what happens on invalid input, missing prerequisites, partial failure, interruption and resumption where relevant. Clarify when operations are repeated, stopped, escalated or rejected. Describe the ordinary no-feature path if the feature is optional.

## 7. Desired workflows and examples

Walk representative user and system journeys end to end. Include the simplest successful use, realistic complex use, disabled/unused feature behaviour, failure and recovery, and interaction with other important existing capabilities. Use concrete illustrative examples without silently turning them into binding thresholds. For each scenario name initiating conditions, participants, operation sequence, expected result, evidence and stopping rule.

## 8. Interfaces, contracts and persistence

Define only necessary APIs, schema fields, CLI commands, events, state, artefacts, configuration and lifecycle. Specify validation, ownership, visibility, update and reuse semantics. Identify any state consistency and concurrency requirements. Explain whether data is persistent, transient or derived, where it belongs, and what invalidates it. Avoid a new storage or versioning layer when existing facilities suffice.

## 9. Integration into the current repository

| Action (reuse / modify / add / move / no change) | Actual or proposed repo-relative path and symbol | Requirement IDs | Change and reason | Consumers / checks | Authority |
|---|---|---|---|---|---|

Show the exact integration seams, including affected entry points, upstream/downstream callers, contracts, data, tests and documentation. Distinguish existing and proposed paths. Identify how existing behaviour and mandatory checks are preserved. Explain proposed removals via pending human disposal where applicable. For a harness feature, address relevant skills, agents, DSL, workflow designer, scheduler, evidence, sessions, permissions and learnings; no new component without justification. Explicitly state any protected edit or missing host capability.

## 10. Suggested pseudocode

Give the central control flow and load-bearing interfaces, with representative failure paths, data checks and stopping conditions. Use the repository's actual conventions and interfaces where known. Label pseudocode as illustrative or normative where appropriate. Do not bury the core operation in unexplained helper calls. Avoid generating production implementation.

## 11. Repository-specific implementation and maintenance rules

Cite the current authority and relevant skills, including exact repo-specific constraints. Translate each applicable rule into a feature-specific design or implementation obligation. Cover smallest sufficient design, dependency justification, direct code, avoidance of bloat and duplicated ownership, scoped edits, safe handling of secrets, protected files, authorised spec edits, no deletion, network and execution boundaries. Follow the repo's naming, formatting, validation and artefact conventions. Explain how plan-elegance, parsimonious and code-style shape the design, and which maintenance reviews are relevant after implementation. Require meaningful behavioural evidence rather than paperwork. Do not propose weakening rules merely for convenience.

## 12. Implementation sequence

Describe a small number of coherent, dependency-ordered increments that make the core product work first. Identify reused files and interfaces, acceptance evidence per increment, integration points and unresolved prerequisites. Name required approvals and independent review where warranted. Separate mandatory work from conditional and optional work. This is a design-level implementation outline; detailed execution plans and worker scopes may be produced later.

## 13. Acceptance test specification

| Test ID | Requirement IDs | Setup / actual entry point | Action | Expected observable result | Evidence / proposed command |
|---|---|---|---|---|---|

Cover normal use, multiple interacting requirements, boundary cases, invalid data, failed dependencies, interruption/recovery, unauthorised use, unused feature behaviour and relevant regressions. Include cases that distinguish a plausible incorrect implementation from a correct one. Use static/unit checks for local invariants and real integration/behavioural runs for product outcomes. Specify commands if supported by current repo evidence; mark proposed commands and external gates. No invented results. Where performance or agent effectiveness matters, define baseline, controls, measurement and success criteria without claiming gains before measurement.

## 14. Requirement traceability and definition of done

| Requirement ID | Design section / integration seam | Acceptance test IDs | Remaining decision or prerequisite |
|---|---|---|---|

State the exact implementation completion conditions, including integrated real behaviour, relevant tests and review. Distinguish design completion, implementation completion and actual verification. Exclude speculative polish from required completion. Include a bounded feedback/learning route only where relevant to the feature.

## 15. Decisions, assumptions and blockers

List all material decisions made without explicit human direction, their rationale and authority. Record unresolved choices, cheapest decisive evidence, owner and whether they prevent planning. Record review performed, findings fixed, independent review status and any unverified repository assumptions. Include a final readiness status and what it permits. Do not claim implementation or test success.
