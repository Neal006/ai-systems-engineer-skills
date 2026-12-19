# Scope Phase

Phase that turns an idea into a brief with a task definition, a baseline and numbers that can be tested.

---

## Purpose

Most AI projects go wrong before any code: the task is vague, nobody knows what the simple option scores, and the success number cannot be measured. Scope fixes these three problems first.

## Commands

| Order | Command | Summary |
|-------|---------|---------|
| 1 | `scope:create` | Define the task, name the baseline, set targets and risk tier, challenge the claims |

## Outputs

- `ai/changes/<id>/brief.md`
- `ai/assumptions.md` updated

## Next Steps

After an approved brief, go to the [Design Phase](design-phase.md): `design:create <change-id>`.
