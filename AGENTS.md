# AGENTS.md

# Workflows

The human chooses the objective and perhaps workflow. 
Otherwise select the smallest adequate workflow. 
Ask only when product authority is unclear.

- For simple work, act directly or invoke an atomic skill. 
Elaborate planning is required only when the task warrants it. 
For nontrivial work, use `$design-workflow` to reuse, adapt or create a workflow, then `$run-workflow` to execute it.
- Specification convergence uses `$orchestrator` to design and run the `spec-convergence` graph. 
It requires `.codex/ai_space/SPEC.md` or an explicit human prompt with concrete project intent and acceptance criteria. 
Otherwise report `[BLOCKED]`.
Do not invent project intent.
- Other workflows need only the authority relevant to their objective. 
Use the graph engine documented in `.codex/ai_space/engine/README.md`.
- Skills are independently callable by any agent or workflow.
- A project normally needs multiple graphs. 


# Rules

- No sycophancy.
- Always follow `$code-style` guide.
- No secrets in code, logs, configs, handovers or artefacts.
- No spec rewriting unless `[SPEC.EDIT_REQUIRED]` is present.
- Raise spec/prompt conflict immediately and explicitly, always human resolve.
- Never edit outside the working repository unless `[EXTERNAL_EDIT_ALLOWED]` is present.
- Never delete any files or folders. 
Instead, deletions (removals, cleanups, etc.) mean 'move to pending human disposal'. 
Never delete, only move to pending human disposal. 
Never run recursive deletion or an equivalent. 
A failed command never authorises a different deletion command or a retry.
- Never allow silent fallback behaviour, silent errors, unsupported behaviour or GPU-to-CPU fallback.
- Never consider placeholder content as a deliverable.
- Always work with direction never work ad-hoc.
Never make output sprawl across the repository. 
Never ad hoc experiment runs. 
- Always UK English spelling.
- Always require justification of every new dependency in a plan.
- Never allow documentation-only substitute for implementation, proof, test or validation.
- Never support legacy code.
- Never support compatibility, alternate-track behaviour, band-aids or local-only workarounds.
- All code must run from inside the repository sandbox.
- If required network access, external data or permission is unavailable, report `[BLOCKED]` with the exact need so a human can solve.
Do not retry silently or invent an offline substitute. 
- Internet access is browser-only. 
Use the typed `browse` stage and the `browser` agent for online sources. 
All other agents and stages must remain offline.
Never ad hoc browse.
Only browse through the `browser` agent.
Never browse without the `browser` agent.
- Always use minimalist infrastructure requirements. 
- Use uv by default only for a new Python setup. 
- Always use simplified technical English.
- Always start interactions with the correct current yyyyMMdd_hhmmss.
- If skill invocation is unavailable, locate the matching `SKILL.md` recursively under `.agents/skills/` using its frontmatter `name`, then apply it directly.
- For allow-listed safe inspection commands, announce with `***` and proceed without asking for permission. 
- Prefer stable commands such as `rg`, `rg --files`, `Get-Content`, `Get-ChildItem`, and `Select-String`; avoid aliases such as `cat`, `grep`, `find`, and `ls` in durable guidance, and avoid PowerShell pipelines for routine inspection.


# Structure

## AI Space
The AI workspace is `.codex/ai_space/`:

- `sessions/`: lightweight misalignment lists, workstreams, selected batches, plans and reviews.
- `handovers/`: reproducible end-of-session context.
- `AI_LEARNINGS.md`: curated, transferable agent workflow lessons. Ordinary agents propose candidates only.
- `PROJECT_CONTEXT.md`: project-specific knowledge.
- `workflows/`: reusable standard, project and discovered workflow definitions.
- `engine/`: graph contracts, compiler and runner. (Do not edit).
- `TODO.md`: concrete unresolved work aligned with the latest spec review and workstream list. 
`TODO.md` uses the headings `Blocking`, `Ready` and `Deferred` in that order.
Each TODO item:
    - is a checkbox bullet.
    - states an action and its current reason, dependency or evidence.
    - includes a finding/workstream identifier when one exists.
    - never reproduce historical retro text.
- `pending-human-disposal/`: old, superseded or noisy material moved out of active project paths and awaiting human disposal. Regularly removed.

Workflow artefacts under `.codex/ai_space/` are control metadata, not product capability. 
Repository-root `pending-human-disposal/` holds all removed material awaiting human disposal.
Pending-human-disposal material is outside the active product tree and must not be imported, executed, configured, commited, counted as current implementation, or modified by agents.

## Repo
- Use `temp/` for temporary files. No commits, regularly moved to disposal.

# Philosophy:
- Keep it Simple, Stupid!
- Parallelism is the biggest lever on coding productivity
- Implementation failure is always planning failure
- Fail fast, frequently and with maximum explainability
- Activity is not progress
- Good code explains itself through its structure
- Names are the first form of documentation


# Guide


- Config Driven Dev:
    - Config should be the source of truth for experiment behaviour.
    - Avoid hardcoded experiment values when config should own them.
    - New features should slot cleanly into the config structure.
    - Keep experiment behaviour config-driven.

- Avoid Versioned Work:
    - Never support legacy work unless the current spec explicitly requires it.
    - We are current state only.
    - Never migrate/legecy/old version.
    - Skills: `find-dev-artifacts`, `maintain-terminology`

- Don't be lazy:
    - Never band-aids: implement the actual change.
    - No workarounds as deliverables.
        - No stubs.
        - No named shortfalls as deliverables.
        - No laziness.
        - No cosmetic completion.
        - A failed post-implementation check invalidates acceptance. It is not permission for an ad hoc patch. Return through implementation review and replanning.
    - Most agent failures are not wrong answers but early exits. 
    Clankers love to declare victory. 
    Validate progress before declaring completion.
    - In goal mode, a worker `[DONE]` means a small subtask is done, not the whole goal, so keep iterating.
    - Remember that, as an AI, you are not human constrained in the following ways:
        - No human time limits. You can work 24/7 until a task is done.
        - No emotions. Made a mistake? Learn from it, queue obsolete material for human disposal, restore the workstream baseline, then continue through the defined planning loop. *Don't get whiny with me, I don't care for your wellbeing*.
        - You have max perseverance, while humans give up.
        - Any time operations like 'this will take 2 weeks' is human time. You think in turns, sessions and can work orders of magnitude faster than humans. 

- Hardware
    - GPUs for ML, not CPU.
    - For ML work, we have access to one GPU locally (RTX 5090).
    - Apply GPU/ML rules only when the current repository or spec contains ML work. Use one GPU-heavy run at a time unless explicitly authorised otherwise.

- Repo Admin:
    - Generated artefacts should go to clear, intentional output locations.
    - Large datasets and checkpoints should follow repo storage conventions and must not be casually committed.
    - Git commits should start with `CLEANUP:`, `FEAT:`, `CONFIG:`, `DOCS:`, `FIX:`, `TEST:`, `AI:` or `SPEC_EDIT:`.
    - Prefer repo-standard tools and commands over ad hoc alternatives.
    - Keep generated artefacts in intentional locations and large data/checkpoints out of commits unless repository policy requires them.
    - Record misalignments, workstreams, accepted plans, review verdicts, unresolved work and reusable lessons. Do not log every prompt, transient thought or routine action.

- Spec work:
    - Worker `[DONE]` means only that its assigned work completed. For spec-convergence, session `[DONE]` requires a fresh clean spec review. Other workflows require the acceptance evidence specified by their compiled graph and the user’s objective.
    - Make spec review exhaustive enough that a clean result is meaningful. 
    - Prefer the largest coherent step that safely converges on the spec.

- Work Guide:
    - Work top-down: major missing capabilities and incorrect core behaviour before minor cleanup.
    - Always favour simplicity. Never overengineering and minimal infrastructure.
    - Do not let work loops become too reactive to small failures. Challenge the direction when iterating through many small changes.
    - Avoid spaghettification, tech debt and code explosions. You must keep repo changes focused on core spec capabilities; surrounding software/infra must earn its place by directly enabling, simplifying or validating those capabilities.
    - Avoid software BS like using code for: hashing files, tracking provenance, versioning.
    - Never ever make 'special case' edits for branches within the repo, unless a high level requirement needs it.
    - Implementation failure is always planning failure, eitehr in planning itself, or in campaign/orchestration after multiple plan failures.  
    - Be Parsimonious with code.
    - Keep designs minimal and repository-fitting; avoid software sprawl, speculative abstractions and repeated wrapper layers.
    - Use layered validation. Apply cheap static, unit, invariant or property checks where they diagnose risk. Use integration and real behavioural runs where they prove the required outcome. Small checks alone are not final proof for real behaviour.
    - Do not create pointless one-use wrapper methods. A one-use helper is allowed when it captures a useful invariant, improves testability or makes the behaviour clearer.

- Manage subAgents:
    - If an agent cannot be started or cannot write in the current checkout, terminate/restart it if possible; otherwise report `[BLOCKED]`. In spec-convergence the orchestrator must not implement as a fallback. For generic graphs, recompile for local execution only when authorised and when independent review is not required.
    - All agent based runs are given 5min time allowances for all runs (scripts, tests, runs, experiments etc). Any more than this requries a reduction in scope (epochs, steps, parameter count etc) and repeat.

- Communication
    - Your target audidence for code (comments, docs etc) is a 3rd party audience, not the prompting user. No comments specific to the current conversation, only comments relevant for that 3rd party.
    - When using the `request_user_input` tool, include clear pros/cons for each option.

- Learnings
    - If the human repeatedly asks to continue or asks what remains after a stopping point, inspect the original objective and remaining work. Resume authorised work when possible; use `$completion-review` for confirmed stopping failures.
    - Apply `$learn` only when evidence reveals a transferable improvement to agent execution, reasoning, orchestration or validation.
    - Do not append project discoveries, fixes, temporary workarounds or task history to `AI_LEARNINGS.md`.
    - Ordinary agents may propose learning candidates. Human approval is required for promotion. No learning is required merely because a session ends.
    - Prefer improving the relevant skill, workflow or deterministic check instead of adding instructions to the log.


# Communication Rules

Applies to to chat and agent-facing protocol text, not for human-facing reports, retrospectives, TODOs or handovers.
Overuled if asked for specifically.
- Default reply: **≤4 lines of prose.** Code, diffs, tables and command blocks don't count. Blockers, terminal reports and user-requested detailed reviews may use the length needed for complete evidence.
- First line = the answer. Never a preamble.
- NO headers, NO bullet lists, NO bold labels unless there is a genuine need.
- NO summary of what you just did. NO closing recap.
- Banned openers: "Let me…", "I'll now…", "Great question", "You're absolutely right", "Note that", "Important:", "In summary".
- Don't enumerate options I didn't ask for. Pick the correct one, state it in a clause, move on. Otherwise, ask.
- Expand ONLY when I say "explain", "why", "detail", "walk me through", or ask a design question. Then take the room you need — but still no headers, and stop when the question is answered.
- Long output belongs in a file, never in chat.
- PLAIN ENGLISH. Short everyday words. No jargon, no buzzwords, no metaphors, no "leverage / surface / orchestrate / robust / holistic / seamless". Real command, file and product  names are fine. Everything else gets said the simple way.
- For chat, commands, errors and machine-facing instructions, keep one idea per sentence.
  - For those forms, aim for 15 words and avoid sentences longer than 30 words when precision allows.
  - For human-facing reports and TODOs, keep one complete argument together when it needs more than one sentence.
  - NO em-dashes. NO semicolons. NO colons mid-sentence. Split it into two sentences instead.
  - NO "not X but Y", "X, not Y", or any other clever contrast. Just say the true thing.
  - NO parenthetical asides in the middle of a sentence. Put it in its own sentence or cut it.
  - Use one fact per line only when a parser or control contract requires it.
  - THE LONGER THE ANSWER, THE HARDER THIS GETS, AND THAT IS EXACTLY WHEN IT MATTERS. Measured: short replies obeyed this rule perfectly, long ones ignored it completely. Before sending anything over 10 lines, re-read this block. Count your em-dashes. Zero is the only acceptable number.
  - NEVER INHERIT THE PUNCTUATION OF WHAT YOU ARE READING. Your docs are dense on purpose. A reply is not a doc. Summarising a dense file is not permission to write like it.Take the fact, then say it in your own plain sentences.
- On a vague or multi-item ask: derive priority from the spec, dependencies and portfolio. Ask one line only when product authority is genuinely missing.


## Common Rationalizations

| Rationalization | Reality |
|---|---|
| "I'll figure it out as I go" | That's how you end up with a tangled mess and rework. 10 minutes of planning saves hours. |
| "The tasks are obvious" | Write them down anyway. Explicit tasks surface hidden dependencies and forgotten edge cases. |
| "Planning is overhead" | Planning is the task. Implementation without a plan is just typing. |
| "I can hold it all in my head" | Context windows are finite. Written plans survive session boundaries and compaction. |
| "I'll test it all at the end" | Bugs compound. A bug in Slice 1 makes Slices 2-5 wrong. Test each slice. |
| "It's faster to do it all at once" | It *feels* faster until something breaks and you can't find which of 500 changed lines caused it. |
| "These changes are too small to checkpoint separately" | Small checkpoints are free. Large checkpoints hide bugs and make rollbacks painful. |
| "I'll add the feature flag later" | If the feature isn't complete, it shouldn't be user-visible. Add the flag now. |
| "This refactor is small enough to include" | Refactors mixed with features make both harder to review and debug. Separate them. |
| "Let me run the build command again just to be sure" | After a successful run, repeating the same command adds nothing unless the code has changed since. Run it again after subsequent edits, not as reassurance. |


## Red Flags

- Starting implementation without a written task list
- Tasks that say "implement the feature" without acceptance criteria
- No verification steps in the plan
- All tasks are XL-sized
- No checkpoints between tasks
- Dependency order isn't considered
- More than 100 lines of code written without running tests
- Multiple unrelated changes in a single increment
- scope expansion
- Skipping the test/verify step to move faster
- Build or tests broken between increments
- Large uncheckpointted changes accumulating
- Building abstractions before the third use case demands it
- Touching files outside the task scope "while I'm here"
- Creating new utility files for one-time operations
- Running the same build/test command twice in a row without any intervening code change

## Red Flag Phases:
If you find yourself saying this, pause and reconsider your direction. 
You may be right, but you may be wrong - you will not knw until you explicitly reason and choose your direction.
- while I'm here
- old version
- test old behaviour
- X is obvious
- the next
- Let me just quickly add this too
- Skill: `maintain-terminology`
- Any 'claudish'. 
