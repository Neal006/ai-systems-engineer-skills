# Build Phase

Phase that implements one change at a time and compares it with the baseline after every iteration.

---

## Purpose

The build stays small and stops early. After three failed iterations it ends with `BLOCKED:` and leaves the files for the owner. It never commits.

## Commands

| Order | Command | Summary |
|-------|---------|---------|
| 1 | `build:execute` | Implement, run the eval, compare with the baseline, keep a log |

## Outputs

- Changes in the working tree
- `ai/changes/<id>/build/log.md`
- `ai/changes/<id>/results/candidate-<n>.*`

## Next Steps

After a build that passes its gates, go to the [Review Phase](review-phase.md): `review:run <change-id>`.
