# Review Phase

Phase that checks a finished change with code, anchored graders, a verifier and an attack pass.

---

## Purpose

Review keeps the judgments honest. Code decides what code can decide. Graders score against written examples. A separate agent rechecks what the author claims.

## Commands

| Order | Command | Summary |
|-------|---------|---------|
| 1 | `review:run` | Run checks, score the anchors, verify claims, report findings |
| 2 | `review:redteam` | Threat-model the change and attack a test target |

## Outputs

- `ai/changes/<id>/review/report.md`
- `ai/changes/<id>/review/redteam-report.md`

## Next Steps

After a clean review, go to the [Ship Phase](ship-phase.md): `ship:check <change-id>`.
