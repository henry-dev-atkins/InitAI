---
name: synthesise
description: Combine supplied findings, preserve disagreements, resolve duplicates and give a concise evidence-backed answer with uncertainty.
---

# Method

Normalise input claims into a common terminology and identify their evidence and scope. Group duplicate findings by cause while preserving independent evidence. Reconcile contradictions by checking assumptions, source authority, measurement context and version; keep unresolved contradictions explicit. Prefer the strongest supported conclusion, not majority vote. Trace every material recommendation to evidence. Return a coherent result, exceptions, uncertainty and the original requirements it addresses; do not fabricate consensus or omit negative results.

## Invocation boundary

Use caller-provided objective, evidence and authority. Return the named result to the caller. Do not choose the next workflow stage or expand permissions. Report missing prerequisites explicitly.
