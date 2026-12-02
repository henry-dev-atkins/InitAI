---
name: reproduce
description: Establish a reproducible observation of the reported defect with expected and actual behaviour, minimal input and limitations.
---

# Method

State the exact expected and observed behaviour, environment, inputs and preconditions. Reproduce using the smallest faithful invocation of the real product; preserve the original failure before reducing the case. Vary one relevant condition at a time to isolate triggers, record frequency and negative controls for intermittent failures. Capture commands, exit status, relevant output and configuration without leaking secrets. If the symptom cannot be reproduced, report that explicitly with attempted conditions and missing evidence; do not infer a fix. If observed behaviour is intended, cite the authoritative requirement. Return outcome, reproduction steps, observations and limitations.

## Invocation boundary

Use caller-provided objective, evidence and authority. Return the named result to the caller. Do not choose the next workflow stage or expand permissions. Report missing prerequisites explicitly.
