# Codex compaction profiles

InitAI installs one global Codex dispatcher from these human-maintained profiles.
The compaction model chooses one profile for each compaction.

Install from the repository root with an explicit external-edit flag:

```text
python -B .codex/ai_space/tools/configure_codex_compaction.py install --apply
python -B .codex/ai_space/tools/configure_codex_compaction.py verify
python -B .codex/ai_space/tools/configure_codex_compaction.py status
python -B .codex/ai_space/tools/configure_codex_compaction.py uninstall --apply
```

The installer changes the Codex user configuration and stores a recoverable backup.
It requires Codex support for `experimental_compact_prompt_file`.

Each profile has frontmatter with `id`, `name`, and `summary`.
Keep profile IDs stable. Add a new profile when the dispatcher reports `PROFILE_GAP`.

The task policy is `.codex/compaction/compaction.toml`. It maps task modes to compatible profiles and defines section actions. Use `preserve` for exact state, `summarise` for compressed evidence, `discard` for routine material, and `forbid` for secrets.

Select a mode during installation when needed:

```text
python -B .codex/ai_space/tools/configure_codex_compaction.py install --task-mode debugging --apply
```

The requested threshold is recorded in the policy. The current Codex integration does not expose a verified threshold setting, so installation reports `host_threshold=unsupported` and does not pretend to enable earlier triggering. A future host setting must pass strict configuration validation before the installer writes it.

The dispatcher may return a `COMPACTION_IMPROVEMENT_PROPOSAL`. Review and record one explicitly:

```text
python -B .codex/ai_space/tools/configure_codex_compaction.py record-proposal --proposal-file proposal.md --name preserve-failed-commands
```

This stores review material under `.codex/ai_space/compaction-proposals/`. It never edits active profiles automatically. Proposals containing likely secrets are rejected.
