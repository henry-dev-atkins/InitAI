# Issue source status — V5

The user's issue bodies, comments and supplied skill texts are authoritative. Do not replace a verbatim skill with an invented paraphrase. This release could inspect the original uploaded ZIP and V4 ZIP, but not the live issue content. The issue listing, all 13 previously identified open issue URLs and the GitHub API were attempted during this revision; issue-page access returned DisabledError, the API could not be opened, and search results did not recover the source. Direct API access from the build environment also failed DNS resolution. This is an access blocker, not evidence that the issues are missing or closed. No issue-specific text is represented as recovered or verified.

| Issue | Previously established subject (not newly verified) | Outstanding source-specific work |
|---|---|---|
| [#3](https://github.com/henry-dev-atkins/InitAI/issues/3) | Frequent prompts | Extract actual prompts and match template procedures. |
| [#11](https://github.com/henry-dev-atkins/InitAI/issues/11) | Planning error | Verify the actual example against preserved plan-review criteria. |
| [#12](https://github.com/henry-dev-atkins/InitAI/issues/12) | Routing improvement | Recover required routing settings and test native selection. |
| [#13](https://github.com/henry-dev-atkins/InitAI/issues/13) | Progress reports | Compare requested wording and measurements to current reports. |
| [#14](https://github.com/henry-dev-atkins/InitAI/issues/14) | Jane Street skills | Review actual linked materials and licences; import only approved content. |
| [#15](https://github.com/henry-dev-atkins/InitAI/issues/15) | Maths skills | Recover exact prompts and incorporate the supplied method. |
| [#16](https://github.com/henry-dev-atkins/InitAI/issues/16) | Workflow wording | Recover supplied wording rather than invent substitutes. |
| [#17](https://github.com/henry-dev-atkins/InitAI/issues/17) | Multi-repo working | Recover linked material and validate design against it. |
| [#18](https://github.com/henry-dev-atkins/InitAI/issues/18) | Skills list | Recover every requested skill and all comments. |
| [#19](https://github.com/henry-dev-atkins/InitAI/issues/19) | Context optimisation | Verify methodology and preservation constraints. |
| [#20](https://github.com/henry-dev-atkins/InitAI/issues/20) | Skills addition | Recover Blueprint and other approved material. |
| [#21](https://github.com/henry-dev-atkins/InitAI/issues/21) | Brainstorm/outside-the-box | Recover exact supplied methods and examples. |
| [#22](https://github.com/henry-dev-atkins/InitAI/issues/22) | Workflow additions | Verify actual stage and composition requirements. |

## Source handoff

On an authorised checkout with an authenticated GitHub CLI, the owner can export issue bodies and comments (including closed issues) with:

```sh
gh issue list --repo henry-dev-atkins/InitAI --state all --limit 1000 --json number,title,body,comments,state,url,updatedAt > initai-issues.json
```

This is a suggested owner-side export, not a command executed here. Check the count against the issue register and retrieve linked attachments separately. Keep the export private if it contains project-specific or sensitive text. For each requested skill, preserve the actual supplied wording subject to necessary path/contract adaptations, document exact edits, and check upstream licensing before importing third-party text. Do not mark this work done merely because a similarly named capability exists.
