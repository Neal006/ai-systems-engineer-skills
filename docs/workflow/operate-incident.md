# operate:incident

Work an incident from traces and versions: find the first wrong step, rank the causes, draft a postmortem and propose regression cases. It never changes production.

---

## Inputs

| Name | Type | Required | Description |
|------|------|----------|-------------|
| `incident` | string | yes | A short description, or a trace id to start from |

## Outputs

In `ai/incidents/<id>/`:

- `analysis.md`, the first wrong step per failure, ranked causes and the changes between the last good and the first bad release
- `postmortem.md`, a blameless draft with actions
- `regression-cases.jsonl`, one case per confirmed failure

## How it runs

1. **Loads context.** It reads the system description and the runbook.
2. **Triages.** It rates severity and lists containment steps for the owner to take. A Critical incident gets the containment advice first.
3. **Finds the first wrong step.** A `trace-analyst` agent tags each failure with the failure taxonomy and lists what changed between releases.
4. **Drafts outputs.** Every claim in the postmortem is marked `confirmed` or `hypothesis`.
5. **Reports what is not known.** It names the check that would settle each open question.

## Next Steps

After containment, run `eval:create` and `build:execute` for the fix, then `review:run`. Add the regression cases before the fix ships.
