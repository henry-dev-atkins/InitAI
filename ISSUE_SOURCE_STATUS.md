# Issue source status — V5

The user's issue bodies, comments and supplied skill texts are authoritative. Do not replace a verbatim skill with an invented paraphrase. Live GitHub issue pages for #3 and #11–#22 are now accessible and have been recovered into the requirements ledger. Complete body capture, comment capture, linked-source retrieval and licence review remain open for the entries marked pending. Do not treat the recovered subjects or summaries as substitutes for exact supplied skill text.

| Issue | Previously established subject (not newly verified) | Outstanding source-specific work |
|---|---|---|
| [#3](https://github.com/henry-dev-atkins/InitAI/issues/3) | Frequent prompts | Ledger recovered the body; complete prompt/comment export remains unproven. |
| [#11](https://github.com/henry-dev-atkins/InitAI/issues/11) | Planning error | Body/comment requirements are represented; full source export remains unproven. |
| [#12](https://github.com/henry-dev-atkins/InitAI/issues/12) | Routing improvement | Body recovered; external model/provider behaviour and native selection remain unverified. |
| [#13](https://github.com/henry-dev-atkins/InitAI/issues/13) | Progress reports | Body recovered; actual long-running report evidence remains limited. |
| [#14](https://github.com/henry-dev-atkins/InitAI/issues/14) | Jane Street skills | Repository, history, issue/PR metadata and MIT licence reviewed; `socratic-tutor` provenance is recorded. |
| [#15](https://github.com/henry-dev-atkins/InitAI/issues/15) | Maths skills | Recovered methods are present; byte-for-byte fidelity for the full supplied body is unproven. |
| [#16](https://github.com/henry-dev-atkins/InitAI/issues/16) | Workflow wording | Body and variants recovered; byte-for-byte comparison for every variant is unproven. |
| [#17](https://github.com/henry-dev-atkins/InitAI/issues/17) | Multi-repo working | Linked material and implementation are present; full cross-repo execution remains unverified. |
| [#18](https://github.com/henry-dev-atkins/InitAI/issues/18) | Skills list | All five links reviewed; three active imports are provenance-hashed and MIT-licensed. Supplemental HTML scaffold was unavailable. |
| [#19](https://github.com/henry-dev-atkins/InitAI/issues/19) | Context optimisation | Issue body/report headings and paths recovered; implementation reconciled with the required inspection, reversible-cleanup and authorised artefact behaviour. No third-party source was imported. |
| [#20](https://github.com/henry-dev-atkins/InitAI/issues/20) | Skills addition | Body/comment and Blueprint link recovered; upstream Blueprint documentation, current contract mirror and MIT licence reviewed. The local capability is an explicitly labelled adaptation rather than a verbatim upstream import. |
| [#21](https://github.com/henry-dev-atkins/InitAI/issues/21) | Brainstorm/outside-the-box | Body/comment recovered and active capabilities are present. |
| [#22](https://github.com/henry-dev-atkins/InitAI/issues/22) | Workflow additions | Body/architecture comments recovered; live native execution remains unavailable. |

## Source handoff

On an authorised checkout with an authenticated GitHub CLI, the owner can export issue bodies and comments (including closed issues) with:

```sh
gh issue list --repo henry-dev-atkins/InitAI --state all --limit 1000 --json number,title,body,comments,state,url,updatedAt > initai-issues.json
```

This is a suggested owner-side export, not a command executed here. Check the count against the issue register and retrieve linked attachments separately. Keep the export private if it contains project-specific or sensitive text. For each requested skill, preserve the actual supplied wording subject to necessary path/contract adaptations, document exact edits, and check upstream licensing before importing third-party text. Do not mark this work done merely because a similarly named capability exists.
