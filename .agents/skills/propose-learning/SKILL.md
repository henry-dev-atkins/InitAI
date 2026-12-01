---
name: propose-learning
description: Classify an observed agent-execution lesson and propose only evidence-backed transferable improvements.
---

Accept an observation and supporting evidence. Check each admission criterion in AI_LEARNINGS.md. Classify project facts, session findings, product requirements, and workflow lessons separately. Prefer an actual improvement to a skill, workflow, agent or deterministic tool. If no qualifying learning exists, return NONE; never invent a lesson to fill a quota.

For a qualifying learning, return a concise candidate containing title, trigger, rule, reason, evidence, and justification for each admission criterion. If a run exists, use `learning propose` to submit the candidate; otherwise return it to the caller. Do not directly edit AI_LEARNINGS.md or promote a learning. Return control to the caller.
