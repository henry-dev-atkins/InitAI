---
name: design-feature
description: Turn a human's request to change the InitAI harness into a selected feature architecture and a complete, repository-grounded product specification. Use for new harness capabilities or substantial harness changes that need exploration, architecture selection and integration design before implementation.
---

# Design a feature

## Objective and boundary

Produce a standalone proposed product specification for a change to the InitAI harness. Another agent can use it to plan implementation without guessing the intended product or repeating architecture discovery. Start from the harness problem, not the presumed feature. Explore several genuinely different mechanisms, select or combine them with the appropriate authority, design the selected system, and map it to the actual repository. The product outcome matters more than the amount of software added.

This is a design and specification skill. It may write the authorised specification artefact, not implement the feature, change repository policy, edit existing authoritative specifications, promote a workflow or create implementation workstreams. A request to design a change to protected infrastructure is not permission to edit it. Follow `AGENTS.md`, nested guidance, the caller's scope and tool permissions. Return control to the caller. The workflow designer owns graph construction and execution.

## Inputs

- Human problem description, intended users, desired effect, constraints and previous decisions. Accept rough notes and conversational descriptions.
- Current repository and relevant authoritative specification, context, tests and guidance. Use the actual checkout or supplied snapshot.
- Selection mode: `human`, `autonomous` or `hybrid`; number of architecture options if specified; authorised output path; any required review or research.
- Existing session/design artefacts, if resuming. Never discard accepted choices on resumption.

Default to human selection for a collaborative exploration request and autonomous selection when the caller explicitly delegates the decision or requests a finished design in one pass. In hybrid mode reserve material product choices for the human and resolve technical details within those choices. An autonomous selection cannot settle missing product authority or a conflict with an authoritative spec. Ask only about decisions that change the product or block a defensible design.

## Method

### 1. Define the problem and authority

Use `$define-goal` and, when needed, `$requirements-discovery` and `$first-principles`. Describe the present difficulty, intended behaviour, users, relevant scenarios and evidence of success. Preserve every explicit request and accepted decision. Assign stable IDs to material requirements; distinguish explicit requirements, repo constraints, proposals, assumptions and open decisions. Record non-goals. Do not convert preferences, suggested mechanisms or speculative improvements into mandatory requirements without authority.

If the objective conflicts with an accepted specification, raise the exact conflict for human resolution. If necessary facts or permissions are missing, record what would resolve them. Proceed on settled scope where useful; do not seal a misleading specification.

### 2. Inspect the current system

Use `$inspect-repo` and `$change-impact-analysis`. Inspect root and relevant nested `AGENTS.md`, accepted spec if present, README, project context, entry points, architecture, actual interfaces, configuration, consumers, tests and relevant existing skills/workflows. In InitAI, consult `python initai.py registry`, `python initai.py workflow list`, `.agents/skills/README.md`, and the engine guide when relevant. Do not read the entire skill catalogue or unrelated source by default.

Trace representative current behaviour from its entry point to outputs and state changes. Locate extension points, duplicated paths, existing utilities, ownership boundaries, protected files, and invariants that must remain true. Identify what can be reused, extended, replaced or removed. Cite repository-relative paths and symbols; distinguish inspected facts, static inference, executed evidence and unknowns. Do not infer implementation from documentation alone. Record snapshot identity if already available; do not add a provenance system.

When external examples would materially change the design, use the authorised `browse` stage and `browser` agent through the caller's workflow. Use `$browser-research` there. Keep external findings separate from repository evidence. Do not browse ad hoc or make unavailable access look like research.

### 3. Generate architecture options

Apply `$brainstorm` before ranking. Generate many materially distinct options for substantial problems (normally 6–10, or the number requested). Do not pad a list where fewer viable mechanisms exist. Include a no-change or existing-capability baseline, a minimal extension and a serious alternative architecture. Consider removing the need, changing boundaries, representing the problem differently, composing existing pieces and changing who owns the behaviour. Use `$outside-the-box` when the framing is too narrow.

For each option give a stable ID, mechanism, illustrative workflow, existing components reused, new components needed, product benefits, limitations, failure modes, permissions/dependencies, implementation and maintenance cost, and cheapest discriminating test. State what requirements it cannot meet. Compare options against the same acceptance criteria and realistic failure scenarios. Mark estimates as estimates. Identify which options are alternatives and which are compatible design dimensions; show useful combinations without turning every combination into another subsystem.

### 4. Select the architecture

Present the options and a concise comparative recommendation. Use `$design`, `$synthesise`, `$assumption-audit` and `$parsimonious` as appropriate. Reject any candidate that fails a binding requirement unless the human changes that requirement. Prefer the least complex adequate option, using evidence and explicit trade-offs rather than invented numerical scores.

- **Human:** present options, recommendation and questions that materially affect the design. Ask for a choice or combination. Stop at the selection boundary only when human selection is actually requested or authority is missing. Save the decision context using the existing authorised session artefact, or return it to the caller. Do not select on the human's behalf.
- **Autonomous:** choose and justify the best supported option or combination within the delegated scope. Continue through the finished specification in the same run. Escalate only material authority conflicts or unresolved decisions that cannot be delegated.
- **Hybrid:** record exactly which choices belong to the human; resolve the remaining engineering choices autonomously after those decisions are supplied.

Record selected, rejected and combined option IDs, reasons, authority, outstanding assumptions and their consequences. Treat human edits to the options as new requirements or decisions according to their wording. On resumption, recheck only affected requirements, options and current repository facts. Return to exploration only when new evidence materially invalidates the selection.

### 5. Design the selected system

Use `$design` and `$plan-elegance`. Specify responsibilities, boundaries, data and state ownership, interfaces, control flow, lifecycle, invariants and error handling. Define how the feature is invoked, configured, selected, used and completed. Include ordinary, optional, repeated, failed, interrupted and resumed workflows where relevant. Walk representative scenarios end to end through actual proposed components, including the no-feature path if the feature is optional. Resolve conflicting controls, concurrency, stale state and failure recovery where they affect behaviour. Show the minimum useful system before extensions.

Use diagrams, example inputs/outputs, contracts and pseudocode only where they clarify the mechanism. Distinguish proposed names and illustrative values from existing APIs and binding requirements. Pseudocode must show the important algorithm, entry/exit conditions, errors and ownership, without hiding critical behaviour behind unexplained helpers. Do not invent runtime guarantees, isolation, determinism or performance gains.

### 6. Integrate with the existing repository

Use the inspection evidence to create a concrete integration map. Identify exact existing files/symbols, their observed role, proposed change, callers/consumers, affected tests and permission needs. Identify justified new files as proposed paths. Include changes to relevant configuration, entry points, schemas, persistence, CLI/API, skills, personas, workflow definitions, docs and validation only when needed. Consider additions, changes, removals and explicit no-changes. Preserve unrelated behaviour and existing mandatory gates. Avoid parallel implementations, duplicate schedulers, registries, new DSLs, redundant wrappers and compatibility paths unless directly required and permitted by repo rules.

For an InitAI change, check stage/skill/agent contracts, effects and scope, graph compilation and the generic scheduler if relevant; reuse existing execution, session, revision and learning mechanisms. Do not assume every feature needs a new stage or a change to the engine. Flag `.codex/ai_space/engine/` as protected under current guidance. Any future edit there needs explicit human resolution of that protection. When implementation removes files, plan the repository's pending-human-disposal process, never deletion. No automatic spec promotion or learning promotion.

Specify dependency justification, behavioural acceptance criteria, and a coherent sequence of implementation increments. Reuse `$blueprint` or `$plan` only if an implementation-ready plan is separately requested. The product spec should establish the intended design and integration, not pretend that implementation planning or validation has already occurred.

### 7. Write the product specification

Use `$write-specification` and `assets/product-spec-template.md`. Write one self-contained Markdown document at the authorised output location. If no write scope is supplied, return the document content or ask the caller to provide an in-repository path. Prefer a distinct proposed feature spec in the existing session or approved docs location. Never overwrite `.codex/ai_space/SPEC.md` or another authoritative spec without the required explicit spec-edit authority and `$spec-edit` process. A draft is not an accepted authority.

The document must carry the original problem, normative requirements with stable IDs, selected design and decisions, desired behaviour and workflows, observed repository facts, exact integration map, useful contracts and pseudocode, repo-specific development rules, implementation sequence, traceable acceptance tests, definition of done and unresolved decisions. Include relevant existing skills by name and explain their concrete role. Include required evidence, expected outcomes, failure tests and no-feature/non-regression checks where applicable. Do not assign fictional measurements or mark unexecuted tests as passed. Keep optional work separate.

### 8. Challenge, revise and finish

Desk-check successful and failing scenarios against requirements and current seams. Apply `$plan-elegance` and `$parsimonious` to the proposal. Use `$code-style` for the intended code and pseudocode. Derive applicable post-implementation review obligations from `$maintain-elegance`, `$maintain-despaghettify`, `$maintain-declutter`, `$maintain-techdebt`, `$maintain-review` and other relevant repo skills; do not trigger a whole-repo maintenance campaign. Use `$adversarial-review` or a fresh independent reviewer when risk or caller requirements justify it. Do not claim independence if no independent reviewer ran. Correct material findings before delivery or state exactly what remains. Use `$done-enough` principles to stop once the requested design deliverable is sufficient, without claiming the product is implemented.

Check every requirement has a design location and an observable acceptance condition. Check every proposed new component serves a requirement or necessary invariant. Check factual path/symbol references. Check the document can be understood without the conversation. Preserve accepted decisions and show where assumptions remain. Use UK English, `$writing-guide` and plain technical language. Stop when these design criteria are met. No speculative roadmap.

## Output and resume contract

Return the specification path or complete content, selected architecture, material decisions, review findings, limitations and status:

- `AWAITING_SELECTION`: a requested human choice remains; return option IDs and the specific decision needed.
- `DRAFT`: useful specification exists but a material requirement, design or integration decision remains open.
- `READY_FOR_PLANNING`: all material design choices are resolved within authority and the proposed spec is complete enough for implementation planning. This does not approve implementation, promote the spec or assert tests passed.
- `BLOCKED`: a necessary source, permission or decision prevents meaningful completion; state the exact missing prerequisite.

Use the existing task/session state if persistence is needed. Keep one durable decision record in the specification or its existing session artefact: original request, requirement IDs, evidence, option IDs, selections, authority, open questions and next design action. Do not create a new state machine, registry or log service for this skill.

## Harness use

Callable directly as `$design-feature`. For nontrivial work, the caller uses `$design-workflow` and `$run-workflow` in accordance with `AGENTS.md`. Existing `goal`, `inspect`, `brainstorm`, `design`, `write-spec`, `review` and `done` stages are sufficient. Use this method across those stages as a shared design brief, with each node performing only its assigned operation and returning its existing typed artefact. A read-only stage must not write the specification. The `write-spec` node may use this skill alongside the registered `write-specification` skill with a narrow authorised output scope. Use ordinary caller/session interaction for human selection; do not fabricate a human approval stage or block a worker waiting for input. The caller owns continuation, revision and final acceptance. A graph must be validated by the existing engine, not merely described.
