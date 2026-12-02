# InitAI corrective snapshot

Based on uploaded commit `b3d29a43eeded043d134e5f45e3f0e603f1470b4`. This is a partial implementation of the revised corrective PR, not an assertion of full completion. Start new graph runs; do not transplant active runtime state. Issues #3 and #12 are intentionally deferred.

## Implemented

- Generic engine `run revise`: validated transactional replacement of the remaining graph, preserving unchanged valid results, invalidating dependents, retaining history, freezing accepted goal nodes and write authority. Nested terminal revision and changes to built-in required stages are restricted.
- Standard spec-convergence uses the graph scheduler, with an explicit clean full conformance gate, after all writes and with a distinct worker. The manager's workflow instructions require planning and independent review. The former runner is still included as a migration fallback; parity of its stricter mechanical plan checks has not been demonstrated. Complete scheduler removal is outstanding.
- Completion-feedback CLI and skill: detect suspicious transcript patterns, distinguish explicit false completion from premature stopping, use reviewed denominators, send confirmed failures to existing learning candidates and deduplicate repeated submissions. Explicit local transcript import is required. Semantic review and evaluation of proposed improvements are agent/human actions, not automatic inference. A genuine measured before/after RSI cycle is still outstanding.
- Native benchmark scaffold: eight real Codex task fixtures, baseline/harness variants, native event collection, explicit execution flag, bounded timeout and workspace-write sandbox. The environment used to prepare this snapshot does not have Codex installed. No actual native run, outcome measurement or false-completion result exists. Product assertions are review obligations; the outer script deliberately does not execute untrusted generated code outside the sandbox. Benchmark scoring remains incomplete.
- Expanded `done-enough` method and terminal mapping; expanded math methods and added problem schema, structural checker, renderer, example and audit resources. These are new adaptations based on issue #15 and #18, not exact copies of the complete original skill packages; the original ETH example is not available in the uploaded files.
- Planning principles, terminology feedback, Git-history investigation and several contradictory entry-point instructions corrected. Existing `first-principles`, `plan-elegance`, `code-style` and the Philosophies to Code By section of AGENTS.md are unchanged. No repository-wide cosmetic refactor performed.

## Issue #18 source decisions (2 December 2026)

- [Issue](https://github.com/henry-dev-atkins/InitAI/issues/18): reviewed its three comments and the linked primary landing pages.
- [No AI Slop](https://gist.github.com/dexhorthy/4cc96f01be5b1208519e75dad250a948): adopt reader effort, evidence, product outcome and accountability principles in workflow design; existing coding philosophy already substantially overlaps. No separate mandatory stage. The linked SHAFT discussion was not independently audited.
- [be-ambitious](https://github.com/robonuggets/be-ambitious): incorporate optional exploration of objective level, investigation depth and solution alternatives into workflow design, subject to scope approval. Avoid a redundant mandatory skill.
- `done-enough`: restore substantive decision method and four verdicts; not byte-identical restoration.
- [PaperOrchestra](https://github.com/google-research/paper-orchestra): research-paper workflow is potentially valuable; defer direct import until its agent and stage contracts are reviewed. No dedicated paper DAG implemented in this snapshot.
- [OpenAIReview](https://github.com/ChicagoHAI/OpenAIReview/blob/main/src/reviewer/skill/SKILL.md): section-level parallel paper review and severity-based finding consolidation are relevant. Existing generic review/research stages can support them; no dedicated paper-review method implemented yet.
- [My-Skills-on-Claude](https://github.com/mkaremm80/My-Skills-on-Claude): the repository describes paper and code understanding (equations, figures and models), not a complete paper-writing pipeline. Investigate its specific skills before any import. No paper-writing skill imported.

## Validation and outstanding work

The original 69 graph-engine/repository tests passed during this correction. The original 20 lexical benchmark cases passed. Five new targeted regression tests exercise DAG revision, frozen goals, write scope, claims, clean convergence and completion learning. These are mechanical tests with fixtures, not real-agent benchmark evidence. The math example passed the structural checker and renderer. The old runner test suite was started; see the recorded results below. All runtime and test-cache files are excluded from the delivery archive.

Outstanding: real native benchmark and independent scoring; measured RSI before/after cycle; full scheduler migration parity/removal; more extensive revision, multi-repository and review-gate integration tests; remaining paper resources; exact original math package comparison; full new-code style audit. Do not close the relevant issues solely on the basis of this snapshot.
