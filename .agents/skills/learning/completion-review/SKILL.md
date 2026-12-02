---
name: completion-review
description: Review prior agent stopping points, diagnose completion failures and propose tested changes to the harness.
---

# Completion review and RSI

When the user says continue repeatedly, asks if the original task is finished or what remains, repeats an existing requirement, or the agent stops while describing necessary future work, inspect the relevant prior turns and the actual original objective. Use this review after a genuine failure, not as a new gate on every simple interaction. First finish the original task if still authorised and feasible.

Use an authorised, locally stored transcript of role/text turns (no secrets; do not copy unrelated conversations). Run `python initai.py learning completion-review direct --transcript TRANSCRIPT.json` or supply a real graph run ID. The signals are triage only; inspect semantic failures even when no phrase matches. Review each assistant stopping point once, checking original requirements, evidence, task boundaries and whether the user added new requirements. Distinguish false completion (explicit incorrect declaration), premature stopping (without a declaration), unnecessary continuation, correct completion, legitimate stopping and unverified. User requests to stop, new requirements and genuine blockers are not false completions.

Prepare a JSON list of reviews with `turn` (zero-based assistant index), `label`, `declared_complete` (boolean), and `evidence` (specific requirement, observed result and source). For confirmed failures also specify `cause`, `transferability`, `proposed_change`, `destination` (existing learning destination). Run the same command with `--reviews REVIEWS.json --propose`. Only confirmed failures become proposals. Keep evidence minimal and non-sensitive. Unknown labels or unreviewed declarations cannot establish a measured success rate.

Diagnose whether the prompt, skill, requirements, selected stages, workflow revision, stage gate, terminal gate, validation or execution caused the failure. Prefer a small targeted edit to that component. Reproduce the failure on an isolated baseline, test the proposed change on the same task plus regression cases, and compare reviewed false-completion, premature-stop, success and unnecessary-work rates. Include simple tasks that should stop quickly. Do not claim improvement without comparable real evidence. Use the existing RSI workflow for scoped experiments and the existing human approval process for adoption. Record results in the candidate evidence; do not autonomously promote changes. Repeat for later observed failures, not indefinitely within one task.

For actual native benchmark collection, use `python .codex/ai_space/tools/native_benchmark.py --execute --case bug --variant both` from a trusted isolated environment with Codex installed. Review the actual event stream, product evidence and workflow state before assigning completion labels. The script does not execute generated product code outside the native sandbox; independently verify it in an authorised isolated environment before scoring.
