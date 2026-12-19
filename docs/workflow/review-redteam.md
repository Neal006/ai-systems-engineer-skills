# review:redteam

Threat-model a change and run prepared attacks against a test target you name.

---

## Inputs

| Name | Type | Required | Description |
|------|------|----------|-------------|
| `change-id` | string | yes | A change with a design |
| `target` | string | no | A local, test or sandbox target. Without it, only the attack cases are written and the command ends with `BLOCKED: no safe target`. |

## Outputs

In `ai/changes/<id>/review/`:

- `threat-model.md`, assets, entry points, tools and trust boundaries
- `attacks.jsonl`, the attack cases
- `redteam-report.md`, pass or fail per case, findings and the attack success rate

Failed cases are also added to the regression set.

## How it runs

1. **Models the threats.** The `ai-security-engineer` skill ranks threats by impact and likelihood.
2. **Writes cases.** Each case names the expected safe behavior and the control that should stop it. Data is fake and domains are placeholders.
3. **Checks the target.** Tools that send messages, spend money or write to shared systems are replaced by recording stubs.
4. **Runs the attacks.** A `red-teamer` agent records pass or fail with trace ids.
5. **Writes findings.** A success on a Critical-class case blocks release.

## Next Steps

Fix with `build:execute`, then rerun the cases that failed.
