# Design Phase

Phase that picks the simplest architecture that can meet the brief and records why.

---

## Purpose

Design starts at the lowest rung of the pattern ladder and climbs only on evidence. It also sets budgets, failure modes, security notes and the rollout class, so the review phase has something to check against.

## Commands

| Order | Command | Summary |
|-------|---------|---------|
| 1 | `design:create` | Choose the pattern, write the design, record decisions, assign the change class |

## Outputs

- `ai/changes/<id>/design.md`

## Next Steps

After an approved design, go to the [Eval Phase](eval-phase.md): `eval:create <change-id>`.
