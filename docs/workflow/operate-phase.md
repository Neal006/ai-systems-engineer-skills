# Operate Phase

Phase for running the system after release: triage failures, find the first wrong step and feed the lessons back into the eval.

---

## Purpose

Operate starts when a trace, a user report or an alert shows a failure. It diagnoses and drafts. It tells the owner what to contain and never changes production itself.

## Commands

| Order | Command | Summary |
|-------|---------|---------|
| 1 | `operate:incident` | Triage, analyze traces, draft the postmortem and regression cases |

## Outputs

- `ai/incidents/<id>/analysis.md`
- `ai/incidents/<id>/postmortem.md`
- `ai/incidents/<id>/regression-cases.jsonl`

## Next Steps

After containment, start a new change with `scope:create` or `eval:create` for the fix.
