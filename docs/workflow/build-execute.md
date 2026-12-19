# build:execute

Implement one change against its eval. The candidate must match or beat the baseline under the gate rules, with the evidence kept.

---

## Inputs

| Name | Type | Required | Description |
|------|------|----------|-------------|
| `change-id` | string | yes | A change with an approved design and a recorded baseline |

## Outputs

- Changes in the working tree, never committed
- `ai/changes/<id>/build/log.md`, with each iteration, its result and its cost
- `ai/changes/<id>/results/candidate-<n>.json` and `.jsonl`
- A proposed commit message whose only trailer is `Change: <id>`

## How it runs

1. **Loads the plan.** It stops when the baseline, gates or design are missing, or when the working tree has unrelated changes.
2. **Plans the smallest change.** The plan goes into the log first. Attended runs wait for a go-ahead.
3. **Iterates up to three times.** Each round makes one focused change, runs the smoke eval and then the standard eval, and compares with `aisecheck.py compare`. Tuning uses dev cases only.
4. **Stops when stuck.** After three failed rounds it ends with `BLOCKED:` and leaves the files as they are.
5. **Records refuted assumptions.** A wrong assumption goes into the ledger and is reported, never worked around.
6. **Verifies the claims.** An independent `verifier` agent checks every claim against the runs.

## Next Steps

Run `review:run <change-id>`.
