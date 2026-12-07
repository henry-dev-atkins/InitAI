# design-feature

A general InitAI skill for designing new features from a human's rough problem description and the actual repository. The Rewarder design process is one example of its use, not a dependency or special case.

## Installation

Install this whole directory at `.agents/skills/human-prompts/add-a-harness-feature/`. It is a human-request entry skill for changing the InitAI harness. It composes existing methods; it does not replace `brainstorm`, `design`, `write-specification`, `blueprint` or `design-workflow`. The included Markdown template is loaded only when preparing the final specification.

The inspected InitAI snapshot (`48405a38a1c75cd1089f60b98c7028590032af9f`) discovers `SKILL.md` files recursively by frontmatter name. The new skill can be invoked directly without changing the engine. Optionally add the following line under Planning and review tools in `.agents/skills/README.md`:

```markdown
- `$design-feature`: Explore and select an architecture for a new InitAI harness capability, design its repository integration and produce a standalone proposed product specification.
```

For generic graph use, the engine requires at least one listed skill to support the stage. Use existing registered primary methods, with `design-feature` as a supporting method where appropriate. In particular, an existing `write-spec` node can list `skills = ["write-specification", "design-feature"]`. The existing `write-spec` stage returns a `specification` artefact whose required payload fields are `requirements` and `unresolved`; return those fields and reference the written Markdown through the existing result protocol. Set a narrow authorised write scope and use a non-authoritative output path. Read-only stages return their typed artefacts rather than writing files. The caller must handle human selection between operations, not simulate a new typed human-input stage.

If first-class primary-method registration is later needed, a human-authorised change to `.codex/ai_space/engine/skill-contracts.json` can map `"design-feature": ["write-spec"]`. That engine directory is protected by current `AGENTS.md`. This package deliberately makes no such edit and requires no `allow_untyped_skills` bypass. It does not install a new workflow template, stage, persona, dependency or executable runtime.

## Example invocation

```text
$design-feature
Problem: Our agents often stop early despite unfinished user requirements.
Use the current repository and its existing guidance.
Brainstorm 10 distinct approaches. Let me select or combine them.
Then design the selected system and write the complete proposed product spec.
```

For a single-pass autonomous design:

```text
$design-feature
Problem: [describe desired behaviour]
Selection mode: autonomous. Compare viable architectures, choose the simplest
adequate design and write a complete repository-grounded product specification.
Do not implement the feature or edit the authoritative spec.
Output: [authorised repository-relative Markdown path]
```

To resume a collaborative design, supply the prior options/decision record and the chosen IDs or requested combination. The skill carries the choices forward rather than restarting exploration.

## Validation and limits

Inspect `python initai.py registry` after installation for the new skill. Use the existing `workflow validate` command on any graph which includes it. For behavioural validation, exercise a small feature with autonomous selection, a substantial feature with human choice followed by resumption, and a request conflicting with existing spec authority. Check the output is a grounded proposed spec, contains the selected design and requirement-to-test trace, and leaves source and authoritative specs untouched. Also test missing repository evidence and a protected integration point. Do not claim native-agent effectiveness until these scenarios have actually run.
