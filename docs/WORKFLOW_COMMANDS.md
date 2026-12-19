# Workflow Commands Reference

The workflow commands take one change to an AI system from idea to release, with the measurement written first. All files they write are plain Markdown, JSON or JSONL in your repository.

---

## Table of Contents

- [How the workflow fits together](#how-the-workflow-fits-together)
- [Before you start](#before-you-start)
- [Where the files go](#where-the-files-go)
- [Command reference](#command-reference)
- [Modes: attended and unattended](#modes-attended-and-unattended)
- [Agents](#agents)
- [The checking script](#the-checking-script)

---

## How the workflow fits together

```
intake (once, for an existing system)
   ┆
   ▼
scope:create ─► design:create ─► eval:create ─► build:execute ─► review:run ─► ship:check
                                                      ▲              review:redteam
                                                      └─ fix ─────────┘
operate:incident  ── a failure after release starts a new change, with its trace turned into a test
```

- Each phase has one page in `docs/workflow/`, named `<phase>-phase.md`, and each command has its own page.
- `design`, `eval`, `build`, `review` and `ship` are required in order. `intake` is recommended before `scope`, and `operate` after `ship`. The order is set in `plugin/commands/workflow-manifest.yaml`.
- A change gets an id such as `C-001` at `scope:create`. Every later command takes that id.

## Before you start

- Work inside a git repository that holds your AI system.
- Have the model provider keys your project already uses available in your environment. The plugin does not read or store them.
- Decide a spend cap for eval runs. Commands that run evals ask for it, or stop when none is set and no one can answer.

## Where the files go

| Path | Written by |
|------|------------|
| `ai/system-description.md`, `ai/observations.md`, `ai/assumptions.md` | `intake`, and every command that finds a wrong assumption |
| `ai/changes/<id>/brief.md` | `scope:create` |
| `ai/changes/<id>/design.md` | `design:create` |
| `ai/changes/<id>/eval-plan.md`, `evals/<feature>/`, `results/baseline.*` | `eval:create` |
| `ai/changes/<id>/build/log.md`, `results/candidate-<n>.*` | `build:execute` |
| `ai/changes/<id>/review/` | `review:run`, `review:redteam` |
| `ai/changes/<id>/ship/readiness.md`, `ai/system-card.md` | `ship:check` |
| `ai/incidents/<id>/` | `operate:incident` |

## Command reference

| Command | Phase | Argument | Runs unattended | Summary |
|---------|-------|----------|-----------------|---------|
| [`intake`](workflow/intake.md) | intake | `[area]` | yes | Describe the system as it is |
| [`scope:create`](workflow/scope-create.md) | scope | `<idea or change description>` | no | Write the brief with a baseline and targets |
| [`design:create`](workflow/design-create.md) | design | `<change-id>` | no | Choose the pattern and write the design |
| [`eval:create`](workflow/eval-create.md) | eval | `<change-id>` | yes | Write the eval and measure the baseline |
| [`build:execute`](workflow/build-execute.md) | build | `<change-id>` | yes | Implement and compare with the baseline |
| [`review:run`](workflow/review-run.md) | review | `<change-id>` | yes | Checks, graders and verifier |
| [`review:redteam`](workflow/review-redteam.md) | review | `<change-id> [target]` | yes | Attack a test target |
| [`ship:check`](workflow/ship-check.md) | ship | `<change-id>` | no | Readiness review; never deploys |
| [`operate:incident`](workflow/operate-incident.md) | operate | `<description or trace id>` | yes | Triage and postmortem draft |

Phase pages: [intake](workflow/intake-phase.md), [scope](workflow/scope-phase.md), [design](workflow/design-phase.md), [eval](workflow/eval-phase.md), [build](workflow/build-phase.md), [review](workflow/review-phase.md), [ship](workflow/ship-phase.md), [operate](workflow/operate-phase.md).

## Modes: attended and unattended

A command runs in one of three modes, and its first step reads `plugin/references/unattended.md`.

- **Attended:** you are there. The command stops at its checkpoints and asks.
- **Unattended:** no one is there, for example a scheduled run. The command takes the most reasonable reading, never asks, and ends with `DONE`, `PARTIAL: <what remains>` or `BLOCKED: <reason>`.
- **Wrong session:** the command cannot ask you anything and nothing says the run is unattended. It runs up to the first step that needs you, writes nothing from there, and ends with `BLOCKED: <command> needs an attended session`.

Commands that approve or sign off (`scope:create`, `design:create`, `ship:check`) always end unattended runs with `BLOCKED:`, because the decision belongs to a person.

## Agents

| Agent | Used by | Job |
|-------|---------|-----|
| `system-reader` | `intake` | Read one area of the system and report with file evidence |
| `eval-writer` | `eval:create` | Write cases, graders and gates |
| `eval-runner` | `eval:create`, `build:execute` | Run an eval under a spend cap and save results |
| `trace-analyst` | `operate:incident` | Tag the first wrong step in each failing trace |
| `red-teamer` | `review:redteam` | Run attack cases against a test target |
| `grader` | `review:run` | Score review items 0, 1 or 2 against anchors |
| `verifier` | `build:execute`, `review:run`, `ship:check` | Recheck claims against runs |

Agents never ask the owner, never start other agents, write only the file named in their brief and end with a `Skills loaded:` line.

## The checking script

`plugin/runtime/aisecheck.py` is called by the commands as `python3 "${CLAUDE_PLUGIN_ROOT}/runtime/aisecheck.py" <command>`.

| Subcommand | Use |
|------------|-----|
| `scan` | Inventory of AI-related code and config |
| `check` | Find secrets, unpinned model ids, unbounded model calls, missing eval files, invalid baselines and large inline prompts |
| `compare` | Paired bootstrap between two per-case result files; exits 1 when the candidate is worse |
| `sample-size` | Cases needed to detect a gain over a baseline rate |
