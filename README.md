# InitAI

InitAI is a reusable harness for composing and running AI-agent workflows.

The repository contains general skills, workflow definitions, a workflow DSL,
and an engine for running controlled agent work.

## Quickstart

Inspect the available skills and workflows:

```sh
python initai.py registry
python initai.py workflow list
python initai.py workflow show bug-hunt
```

Start a workflow for a real task:

```sh
python initai.py run start bug-hunt --objective "Fix the parser" --write-scope src
```

Inspect the workflow library:

```sh
python initai.py workflow catalogue --out temp/catalogue.html
python initai.py workflow visualise bug-hunt --format mermaid
```

For ordinary work, give the agent the objective and let the workflow composer
choose or build the smallest suitable workflow. Simple work can use a skill
directly without creating a graph.

## The system at a glance

```mermaid
flowchart LR
    OBJECTIVE[Plain-English objective]
    COMPOSER[Workflow composer]
    LIBRARY[Workflow library]
    DSL[Workflow DSL]
    SKILLS[Reusable skills]
    AGENTS[Agent roles]
    ENGINE[Workflow engine]
    EVIDENCE[Evidence and results]
    REPO[Target repository]

    OBJECTIVE --> COMPOSER
    LIBRARY --> COMPOSER
    SKILLS --> COMPOSER
    COMPOSER --> DSL
    DSL --> ENGINE
    AGENTS --> ENGINE
    SKILLS --> ENGINE
    ENGINE --> EVIDENCE
    ENGINE --> REPO
```

Skills provide reusable methods. The workflow composer selects, adapts, or
creates a graph from those methods. The DSL defines the graph that can run.
Agents execute assigned work. The engine controls claims, scopes, resources,
state, evidence, and completion.

## Normal execution flow

```mermaid
flowchart LR
    A[Objective] --> B[Select or compose workflow]
    B --> C[Compile and validate DSL]
    C --> D[Claim executable work]
    D --> E[Run skills with assigned agents]
    E --> F[Record evidence]
    F --> G[Validate results]
    G --> H{Complete?}
    H -->|No| B
    H -->|Yes| I[Return result]
```

The engine does not replace agent judgement. It controls what work is allowed,
records what happened, and prevents unsupported completion claims.

## Skills

Skills live under `.agents/skills/`. They are independently callable
instructions for common agent work.

Examples include:

- Discovery: `inspect-repo`, `requirements-discovery`, `research`
- Reasoning: `brainstorm`, `design`, `assumption-audit`
- Planning: `define-goal`, `plan`, `plan-review`, `change-impact-analysis`
- Implementation: `implement`, `integrate`, `test-driven-development`
- Validation: `test`, `validate`, `conclude`, `done-enough`
- Maintenance: `maintain-review`, `maintain-techdebt`, `repo-clean`
- Workflow control: `design-workflow`, `run-workflow`, `workflow-explain`

A workflow can use several skills in one graph. A skill can also be invoked
directly when a graph would add no useful control.

## Workflow composer and library

The workflow composer uses the available skills, agents, workflow contracts,
resource rules, and the task objective to select or create a graph.

Workflow definitions are stored in:

```text
.codex/ai_space/workflows/standard/
.codex/ai_space/workflows/project/
.codex/ai_space/workflows/discovered/
```

Standard workflows cover feature work, bug investigation, offline research,
experimentation, optimisation, maintenance, architecture, planning, maths,
readiness, specification work, workflow design, and spec convergence.

Project workflows hold reviewed project-specific definitions. Discovered
workflows are candidates that need review before reuse.

List or inspect them with:

```sh
python initai.py workflow list
python initai.py workflow show WORKFLOW
python initai.py workflow validate WORKFLOW
python initai.py workflow visualise WORKFLOW --format mermaid
```

## The workflow DSL

The DSL describes an executable graph. It defines workflow identity, inputs,
stages, skills, agents, dependencies, scopes, resources, retries, recovery, and
completion gates.

A workflow definition uses TOML like this:

```toml
[workflow]
id = "example"
description = "Inspect a repository and produce a plan"
status = "project"

[inputs]
required = ["objective"]

[completion]
node = "plan"

[nodes.inspect]
stage = "inspect"
skills = ["inspect-repo"]
agent = "self"
executor = "local"
depends_on = []

[nodes.inspect.inputs]
objective = "$input.objective"

[nodes.plan]
stage = "plan"
skills = ["plan"]
agent = "self"
executor = "local"
depends_on = ["inspect"]

[nodes.plan.inputs]
objective = "$input.objective"
inspect = "inspect.findings"
```

The exact stage contracts and graph rules are documented in [the engine
guide](.codex/ai_space/engine/README.md). The specialised runner contracts are
documented in [.agents/workflow/README.md](.agents/workflow/README.md).

## Running and inspecting work

The main entry point is `initai.py`:

```sh
python initai.py registry
python initai.py workflow list
python initai.py workflow catalogue --out temp/catalogue.html
python initai.py workflow show WORKFLOW
python initai.py workflow validate WORKFLOW
python initai.py workflow visualise WORKFLOW --format mermaid
python initai.py run start WORKFLOW --objective "..." --write-scope PATH
python initai.py run list
python initai.py run status RUN
python initai.py run next RUN
python initai.py run visualise RUN --format svg
```

The engine guide covers claims, evidence, scopes, resources, pause and resume,
selective recovery, workflow retention, dynamic expansion, and learning
proposals.

## Repository layout

```mermaid
flowchart TB
    ROOT[InitAI repository]
    ROOT --> RULES[AGENTS.md]
    ROOT --> ENTRY[initai.py]
    ROOT --> SKILLTREE[.agents/skills/]
    ROOT --> SPECIAL[.agents/workflow/]
    ROOT --> CONTROL[.codex/]
    CONTROL --> ENGINE[.codex/ai_space/engine/]
    CONTROL --> WORKFLOWS[.codex/ai_space/workflows/]
    CONTROL --> AGENTDEFS[.codex/agents/]
    CONTROL --> SESSIONS[.codex/ai_space/sessions/]
```

- `AGENTS.md` defines repository rules and work routing.
- `initai.py` is the command-line entry point.
- `.agents/skills/` contains reusable agent methods.
- `.agents/workflow/` contains specialised workflow contracts.
- `.codex/ai_space/engine/` contains the generic compiler, runner, and contracts.
- `.codex/ai_space/workflows/` contains standard, project, and discovered graphs.
- `.codex/agents/` contains agent definitions used by the workflows.
- `.codex/agents/browser.toml` is the sole web-capable agent. Online research must pass through the typed `browse` stage.
- Use the standard `web-research` workflow when external online evidence is required. The older workflow runner cannot dispatch browser work.
- `.codex/ai_space/sessions/` contains durable workflow evidence and handovers.

## Safety and authority

Workflows declare their allowed read and write scopes. The engine records claims,
inputs, outputs, and validation evidence for each executable node.

Failed validation cannot produce a completed run. Spec edits require explicit
authority. Removed material is moved to `pending-human-disposal/` for a human
to handle later. Agents must never delete that folder or its contents.

## Optional features

Spec convergence is one standard workflow among many. Other optional features
include workflow retention, pause and resume, selective recovery, graph
expansion, learning proposals, Codex compaction profiles, and native-agent
benchmarking in an authorised isolated environment.

## Further reading

- [Engine guide](.codex/ai_space/engine/README.md)
- [Workflow contracts](.agents/workflow/README.md)
- [Skills guide](.agents/skills/README.md)
- [Repository rules](AGENTS.md)
