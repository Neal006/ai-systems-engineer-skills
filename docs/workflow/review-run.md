# review:run

Review a finished change with deterministic checks, anchored graders and an independent verifier.

---

## Inputs

| Name | Type | Required | Description |
|------|------|----------|-------------|
| `change-id` | string | yes | A change with a build log and candidate results |

## Outputs

In `ai/changes/<id>/review/`:

- `check.json`, the output of `aisecheck.py check`
- `judgment-change.md`, scores for A01 to A12
- `judgment-docs.md`, scores for D01 to D03
- `verification.md`, the claim check
- `report.md`, findings by severity with the overall result

## How it runs

1. **Finds the evidence.** It computes the diff against the merge base and reads the build log and results.
2. **Runs the checks.** Secrets, unpinned models, unbounded model calls, missing eval files and invalid baselines are decided by code, not by a model.
3. **Scores the anchors.** Two `grader` agents score each item 0, 1 or 2 against written examples. They see the diff and the results, not the author's summary.
4. **Verifies the claims.** A `verifier` agent reruns what the author says was run.
5. **Reports.** A `flag-only` item with a 0 is listed and does not block. A `gating` item with a 0, or any Critical finding, blocks.

## Next Steps

Fix findings with `build:execute`, then run `review:redteam` for changes that touch tools, retrieval or untrusted content, and `ship:check` when review is clean.
