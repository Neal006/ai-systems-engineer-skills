# Ship Phase

Phase that fills the launch readiness review and recommends ready or not ready.

---

## Purpose

Ship collects evidence and leaves the decision to people. The command never deploys, merges or sends a message.

## Commands

| Order | Command | Summary |
|-------|---------|---------|
| 1 | `ship:check` | Recheck the numbers, fill the readiness review, update the system card, recommend |

## Outputs

- `ai/changes/<id>/ship/readiness.md`
- `ai/system-card.md`

## Next Steps

After sign-off, the release owner runs the staged rollout. Use the [Operate Phase](operate-phase.md) when something fails.
