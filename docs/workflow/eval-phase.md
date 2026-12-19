# Eval Phase

Phase that writes the measurement first and records a baseline, before any build work starts.

---

## Purpose

This is the AI counterpart of a failing test. The eval, the gates and the baseline exist before the change, so improvement is measured and not felt.

## Commands

| Order | Command | Summary |
|-------|---------|---------|
| 1 | `eval:create` | Write the eval plan, cases, graders and gates, then run the baseline |

## Outputs

- `ai/changes/<id>/eval-plan.md`
- `evals/<feature>/`
- `ai/changes/<id>/results/baseline.json`

## Next Steps

After a recorded baseline, go to the [Build Phase](build-phase.md): `build:execute <change-id>`.
