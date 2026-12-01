# InitAI v2 — branch review notes

## Scope and decisions

Built from the supplied `InitAI-main (1)(2).zip` snapshot, not a newer GitHub branch. This is a complete replacement repository tree, not a patch and not a Git history. Copy hidden directories as well as root files when reviewing on a new branch. The root `AI_SPACE/` directory is replaced by `.codex/ai_space/`; do not leave both active. Move old local session artifacts to an archive before switching; do not attempt to resume old sessions on changed contracts. No product specification is invented.

The original 64 skill documents and 15 agent persona files are retained. The new tree contains 95 skill documents and 18 agent persona files. Of the 80 original instruction files (including AGENTS.md), 58 are text-identical after newline/BOM normalisation, 5 differ only by path/name migration, and 17 have substantive changes. All original personas retain their wording apart from path migration. New skills and personas are additive. The original convergence runner remains specialised rather than being replaced by a weaker generic graph. The two runners share a project lock and mutually exclude active claims. Graph runs can overlap when scopes and exclusive resource claims permit it.

## Delivered

- File-backed workflow library: standard, project and discovered definitions; automatic deduplicated retention of parameterised custom definitions; separate concrete run inputs and state; candidate review before reuse/promotion.
- Fourteen standard workflows (thirteen general graph definitions and the original specialised convergence workflow).
- General compiler, independent stage/skill/agent registries, dependency and artifact bindings, local/delegated execution contracts, bounded retries, nested non-repeating workflows, lifecycle operations, shared reservations, observed-change audit and evidence gates.
- Workflow designer and execution skills, registry/CLI discovery and deterministic Mermaid, SVG, HTML and ASCII rendering. Example visual files are under `.codex/ai_space/workflows/examples/`.
- Centralised workspace path migration, including scripts, rules, hooks, schemas and tests; workflow-only learning admission policy, candidate proposals, explicit promotion, separate project context, and archived original learning log.
- Additional skills for goal/inspection/design, assessment, diagnosis, research, experimentation, mathematical problem design/solving/verification, done-enough, context optimisation, workflow evaluation and brainstorming.

## Instruction preservation / substantive edits

Most substantive changes are a short context paragraph inserted after skill frontmatter. It limits convergence-specific instructions to that contract and allows direct invocation with caller-supplied inputs. It does not rewrite the skill's reasoning method. The learning skill needed a new candidate-only write policy; root instructions needed new workflow selection and execution routing, the workspace move, and learning classification. Session start/end wording was changed to distinguish generic runs from convergence sessions. The deletion wording was clarified to match existing safety tests. The malformed external compaction profile is retained as an inert archived text file: it contained non-project instructions and lacked a valid profile contract. Do not load that archive as an active prompt.

- `.agents/skills/learning/learn/SKILL.md`: 19 removed/changed lines, 6 added/changed lines after normalising path names.
- `.agents/skills/learning/retro/SKILL.md`: 0 removed/changed lines, 4 added/changed lines after normalising path names.
- `.agents/skills/maintain/thorough-removal/SKILL.md`: 1 removed/changed lines, 1 added/changed lines after normalising path names.
- `.agents/skills/orchestrator/SKILL.md`: 0 removed/changed lines, 4 added/changed lines after normalising path names.
- `.agents/skills/planning/plan-preflight/SKILL.md`: 0 removed/changed lines, 4 added/changed lines after normalising path names.
- `.agents/skills/planning/plan-review/SKILL.md`: 0 removed/changed lines, 4 added/changed lines after normalising path names.
- `.agents/skills/planning/plan/SKILL.md`: 0 removed/changed lines, 4 added/changed lines after normalising path names.
- `.agents/skills/session/progress-report/SKILL.md`: 0 removed/changed lines, 4 added/changed lines after normalising path names.
- `.agents/skills/session/session-clean/SKILL.md`: 0 removed/changed lines, 4 added/changed lines after normalising path names.
- `.agents/skills/session/session-compact/SKILL.md`: 0 removed/changed lines, 4 added/changed lines after normalising path names.
- `.agents/skills/session/session-end/SKILL.md`: 1 removed/changed lines, 5 added/changed lines after normalising path names.
- `.agents/skills/session/session-start/SKILL.md`: 1 removed/changed lines, 5 added/changed lines after normalising path names.
- `.agents/skills/spec/conformance/SKILL.md`: 0 removed/changed lines, 4 added/changed lines after normalising path names.
- `.agents/skills/spec/spec-edit/SKILL.md`: 0 removed/changed lines, 4 added/changed lines after normalising path names.
- `.agents/skills/working/done/SKILL.md`: 0 removed/changed lines, 4 added/changed lines after normalising path names.
- `.agents/skills/working/workflow-structure/SKILL.md`: 0 removed/changed lines, 4 added/changed lines after normalising path names.
- `AGENTS.md`: 17 removed/changed lines, 17 added/changed lines after normalising path names.
## GitHub issue design coverage

| Issue | Treatment |
|---|---|
| #3 Frequent prompts | Standard workflows and natural-language designer. |
| #11 Planning error | Plan assessment method and explicit evidence requirements. |
| #12 Routing | Registry capabilities and reasoning profiles; actual native model availability remains provider-controlled. |
| #13 Progress reporting | Run status, evaluation counts and diagrams plus retained convergence reporting. |
| #14 Jane Street skills | No unverified upstream import; external source/history not part of the ZIP. |
| #15 Math brainstorming | Separate problem-design, solving and verification capabilities and math workflow. |
| #16 Findings wording | Existing findings-based convergence retained; generic graph artifact contracts support other tasks. |
| #17 Multi-repo | Same authorised repository may contain multiple work areas; no new external-repository mount or permission mechanism. True cross-repo scheduling is deferred pending a safe workspace design. |
| #18 Skills list | Done-enough and additional reusable skills; external comments not provided in snapshot. |
| #19 Context optimisation | Atomic context-optimisation method; existing compaction and read guard retained. |
| #20 Skills addition | Design and planning capabilities; no unverified external Blueprint import. |
| #21 Brainstorm and outside-the-box | Independent skills. |
| #22 Workflow additions | General graph compiler, scheduler, library, selection and visualisation. |

The issue register is based on the earlier review, not a fresh exhaustive verification of every issue and linked external source.

## Validation and remaining risks

The graph suite passed 25 tests after integration changes. Original DAG-contract tests (5), executor-contract tests (4), planning tests (3), progress tests (4), maintenance tests (8), tools tests (9), hook tests (10), and safety tests (2) passed. The original 29-test convergence suite was run before the final shared-lock integration and returned three failures/errors. The invalid DAG fixture was corrected to supply the required executor profile definitions; the repository-boundary test now checks the JSON CLI's actual error stream (stdout or stderr); the obsolete-archive assertion is explicitly skipped when both historic files are absent from the supplied snapshot. The targeted rerun of the boundary and concurrent-claim tests passed, with the archive test skipped. The entire long convergence suite has not been rerun against the final tree. The specialised workflow configuration passed its checker.

The graph scheduler is intentionally agent-driven: it cannot launch native Codex subagents directly, authenticate worker identity, force model selection, or judge the truth of semantic evidence. Actual native delegation is performed by the orchestration agent via the execution skill. No live Codex multi-agent run, Windows PowerShell integration or Windows file-lock runtime was available in this environment. Claims and file inventories are advisory and retrospective, not an OS security boundary. No guarantee of hard isolation or complete concurrent edit attribution is made. Resume conservatively restarts when the repository has changed. Convergence evidence must be explicitly invalidated after external modifications; the specialised runner is not a general graph execution engine. Nested repeating workflows require separate runs. The learning curator's explicit human-approval flag is an attestation rather than authenticated user approval. External linked issue materials, cross-repository execution and fully automatic workflow promotion are not implemented.

Review the code and test the native execution flow on a disposable branch and inside your existing sandbox before merging. Do not enable broader permissions to make a workflow run.
