---
name: run-experiment
description: Execute the specified bounded experiment within the authorised scope.
---

# Method

Execute exactly the assigned experimental arm against the accepted protocol. Check the baseline, input data, configuration, environment, seed and resource allocation. Use only authorised output paths. Record the actual command, conditions, measurements with units, sample count, anomalies and exit status. Preserve raw observations or reference the exact accessible artifact. Do not change parameters after seeing results unless a new explicitly labelled trial is authorised. Mark invalid runs and explain why; do not substitute expected results. Verify required correctness checks. Return arm identity, measurements, conditions, evidence and deviations.

## Invocation boundary

Use caller-provided objective, evidence and authority. Return the named result to the caller. Do not choose the next workflow stage or expand permissions. Report missing prerequisites explicitly.

For a `trial` stage, write generated files only in the claim's `scratch_path`. Copy the minimum required inputs there before changing them; do not mutate shared source, the baseline, or another arm. If an experiment cannot be isolated, report blocked and let the caller redesign the resource allocation. Return the exact reproducible intervention and retained artifact reference so the accepted change can be applied separately. Measurements should include `metric`, `value`, units, sample count and conditions. A rejected hypothesis or adverse measured effect is a valid result, not a failed execution.
