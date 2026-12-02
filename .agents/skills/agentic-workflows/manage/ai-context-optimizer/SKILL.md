---
name: ai-context-optimizer
description: Audit a repository's context for token waste, stale or duplicated documentation, unsafe prompt injection and reversible cleanup opportunities.
---

# AI Context Optimization Report

Inspect the repository structure and identify context bloat before proposing any change. Review markdown-heavy areas, duplicated specifications, obsolete or stale workflow files, repeated instructions, irrelevant context, files suitable for summaries, files suitable for pending human disposal folders and files that should not enter future prompts.

Return a report with a context health score from 0 to 100, main token-waste sources, duplicate or overlapping documents, outdated or stale documents, recommended active context, proposed summaries, pending human disposal candidates and review-needed items. Explain the evidence for every recommendation.

Use these report headings:

- AI Context Optimization Report
- Context Health Score
- Main Token Waste Sources
- Duplicate or Overlapping Documents
- Outdated or Stale Documents
- Summary Candidates
- Pending Human Disposal Candidates
- Keep Active
- Review Needed
- Recommended Cleanup Plan
- Future Context Injection Rules
- Estimated Token Reduction

When explicitly authorised to create artefacts, use `docs/ai-context-summary.md`, `docs/context-index.md` and `docs/pending-human-disposal/`. Move duplicate or stale Markdown into `docs/pending-human-disposal/` only after user approval.

## Required inspection and output behaviour

Scan the repository structure and documentation-heavy areas. Identify bloated
Markdown, outdated documentation, duplicated specifications, old workflow
files, unnecessary long-running notes, repeated instructions, irrelevant
context, files that should be summarised, files that should be queued for human disposal and
files that should not be injected into future prompts. Create the context
optimization report and recommend what should be kept active, summarised,
queued for human disposal, merged or ignored. Propose the safe cleanup plan before any move.

When the caller explicitly authorises artefacts, use commands equivalent to:

```text
create docs/ai-context-summary.md
create docs/context-index.md
create docs/pending-human-disposal/
move duplicate or stale Markdown into docs/pending-human-disposal/ only after user approval
```

Create a compact AI-facing context summary for future agents only when that
output is authorised. Do not modify source code unless explicitly asked. Do
not assume old files are useless only because they are old. Preserve
architecture decisions, API contracts, database schema notes, security notes,
deployment notes and active roadmap items. Treat cleanup as reversible. When
uncertain, classify the item as `review needed` instead of `pending human disposal`.

Create a compact AI-facing context summary only when the caller authorises that output. Preserve architecture decisions, API contracts, database schema notes, security notes, deployment notes and active roadmap items. Do not modify source code. Do not delete or move files automatically. Prefer pending human disposal folders and summary files. Treat cleanup as reversible. When uncertain, classify the item as review needed.
