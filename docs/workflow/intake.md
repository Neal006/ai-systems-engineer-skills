# intake

Read an existing AI system and write down how it works today, so every later command starts from facts and not guesses.

---

## Inputs

| Name | Type | Required | Description |
|------|------|----------|-------------|
| `area` | string | no | Limit the pass to one area: `models`, `retrieval`, `agents`, `safety` or `evals-ops`. Without it, the whole system is covered. |

## Outputs

- `ai/system-description.md`, with the components, data flows, models and versions, prompts, tools, eval coverage, monitoring and known gaps
- `ai/observations.md`, with what the readers saw and could not confirm
- `ai/assumptions.md`, the ledger of things taken as true, each with a verdict

## How it runs

1. **Checks the mode.** It reads `references/unattended.md` and stops at the first checkpoint when no one is there to answer.
2. **Starts the readers.** Read-only `system-reader` agents each take one area of `references/intake/checklist.md` and report what they found, with file paths.
3. **Separates fact from guess.** Every claim in the description cites a file or a run. Anything the readers could not confirm goes to the assumptions ledger, not into the description.
4. **Writes the three files.** It never edits application code.
5. **Reports the gaps.** It prints what is missing most often: no eval, no trace, no version on a prompt, no owner for a tool.

## Next Steps

Run `scope:create` with the idea or change you want to make.
