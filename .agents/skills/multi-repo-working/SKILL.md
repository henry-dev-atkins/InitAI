---
name: multi-repo-working
description: Plan and execute authorised work across multiple repositories from a central Home Repo using explicit repository-qualified scopes, artefacts and worktrees.
---

# Home Repo method

Use one central Home Repo for shared skills, steering files, wiki pages, settings and tooling. Start the agent from that Home Repo. Keep target repositories as explicit literal paths in the authorised repository manifest. Group paths by domain when the repository set is large so context is loaded progressively.

Before execution, resolve every target to a Git repository root and assign a stable repository ID. Require explicit authority for each repository and qualify every read scope, write scope, changed file and evidence artefact with its repository ID. Reject an unlisted repository, an ambiguous path, a path outside its repository root and an artefact without a repository-qualified path.

Use separate worktrees when concurrent agents may edit the same repository. Keep claims, resources and write scopes distinct. Do not copy shared skills into target repositories. Report repository ID, root, scope, worker, changed artefacts, validation commands and unresolved limitations for every stage.

Prefer a monorepo only when repository boundaries and access policy permit it. The Home Repo pattern is a central coordination and context layout. It does not grant access to target repositories, bypass filesystem restrictions or prove that a worker stopped.
