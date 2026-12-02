---
name: inspect-repo
description: Inspect the relevant source, tests and documentation.
---

# Method

Start at the public behaviour or failing entry point, not at arbitrary directories. Inventory manifests, entry points, tests and authority files; trace the call/data path through interfaces and configuration. Read consumers as well as producers. Use targeted search for symbols and check dynamic loading or generated sources before concluding code is unused. Record observed facts with paths and symbols, distinguishing static inference from executed behaviour. Identify unknown areas and contradictions. Return findings, relevant paths, observed behaviour and limitations; do not propose a refactor merely because an implementation differs from your preferred design.

## Invocation boundary

Use caller-provided objective, evidence and authority. Return the named result to the caller. Do not choose the next workflow stage or expand permissions. Report missing prerequisites explicitly.
