# Intake: Adopt an Existing AI System

Use `intake` when you inherit an AI system, or when nobody on the team can say which models, prompts, tools and evals it uses. The command reads the system and writes down what is true today. It changes no application code.

---

## What it writes

| File | Contents |
|------|----------|
| `ai/system-description.md` | Components, data flows, models and versions, prompts, tools, retrieval, guardrails, eval coverage, monitoring, owners and known gaps |
| `ai/observations.md` | What the readers saw, including things they could not confirm |
| `ai/assumptions.md` | The ledger of things taken as true, each with a verdict: `verified`, `unverified` or `refuted` |

Every statement in the description cites a file path, a run id or a trace id. A claim without evidence goes to the assumptions ledger.

## How it runs

1. **Reads the checklist.** `plugin/references/intake/checklist.md` has ten sections: purpose and users, entry points and flow, models and prompts, retrieval and data, tools and agents, guardrails and privacy, evaluation, release and operations, observations to record, and output.
2. **Starts the readers.** Read-only `system-reader` agents each take one area. They never edit, never ask you anything and never start other agents.
3. **Separates fact from guess.** The command merges the reports, keeps what has evidence and moves the rest to the ledger.
4. **Prints the gaps.** The most common ones: no eval, no trace, an unversioned prompt, a tool with no owner, a model alias that can change under you.

## Running a single area

```text
/intake              the whole system
/intake models       models and prompts (checklist section 3)
/intake retrieval    retrieval and data (section 4)
/intake agents       tools and agents (section 5)
/intake safety       guardrails and privacy (section 6)
/intake evals-ops    evaluation, release and operations (sections 7 and 8)
```

## Running without you

`intake` is an evidence command, so it can run unattended, for example on a schedule. It then writes its three files and ends with `DONE` or `PARTIAL: <what remains>`. See `plugin/references/unattended.md`.

## Why run it first

Later commands read these files. `scope:create` uses the description to find the non-AI baseline and the data you already have. `design:create` uses it to avoid proposing a component that already exists. `operate:incident` uses it to find the runbook and the versions in play. Without it, those commands start from guesses.

## Next

Run `scope:create` with the change you want to make. See [Workflow Commands](WORKFLOW_COMMANDS.md).
