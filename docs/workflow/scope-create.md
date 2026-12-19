# scope:create

Turn a rough idea or a change request into a brief with a task definition, a baseline, success numbers and a risk tier.

---

## Inputs

| Name | Type | Required | Description |
|------|------|----------|-------------|
| `idea` | string | yes | The idea or change, in a sentence or a paragraph |

## Outputs

- `ai/changes/<id>/brief.md`, with the task, users, inputs and outputs, non-AI baseline, metrics and targets, risk tier, cost and latency budget, and what is out of scope
- `ai/assumptions.md` updated with every assumption the brief makes

## How it runs

1. **Reads the system.** It uses `ai/system-description.md` when it exists.
2. **Defines the task.** The `ai-feature-scoper` skill writes the task so that two people would label the same output the same way.
3. **Sets a baseline.** It names the simplest non-AI or small-model option and what it scores or costs. A target without a baseline is not accepted.
4. **Challenges the brief.** The `ai-claims-auditor` skill looks for leakage, demo-only evidence and numbers that will not hold in production.
5. **Waits for approval.** Attended runs stop for the owner. Unattended runs set status to `draft` and end with `BLOCKED:`.

## Next Steps

Run `design:create <change-id>` once the brief is approved.
