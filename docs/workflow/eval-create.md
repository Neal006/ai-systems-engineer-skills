# eval:create

Write the eval before the build and record a baseline that shows where the system fails today.

---

## Inputs

| Name | Type | Required | Description |
|------|------|----------|-------------|
| `change-id` | string | yes | A change with an approved brief and design |

## Outputs

- `ai/changes/<id>/eval-plan.md`, with criteria, dataset, baselines, graders, comparison method and gates
- `evals/<feature>/`, with cases (JSONL), graders and `gates.yaml`
- `ai/changes/<id>/results/baseline.json` and `baseline.jsonl`, with metrics, intervals, slices and versions

## How it runs

1. **Loads the plan.** It stops when the brief or the design is not approved.
2. **Sizes the test.** `aisecheck.py sample-size` gives the number of cases needed to see the target gain. When there are fewer cases, the plan says so.
3. **Writes cases and gates.** An `eval-writer` agent covers typical, hard, edge, negative and adversarial cases, keeps a held-out split and writes thresholds before any result exists.
4. **Runs the baseline.** An `eval-runner` agent runs the current system or the non-AI baseline under a spend cap.
5. **Checks the files.** `aisecheck.py check` looks for missing ids, duplicated cases and baselines that cannot be compared.
6. **Confirms the target is reachable.** When the baseline already meets the target, the change may not be needed, and the command says so.

## Next Steps

Run `build:execute <change-id>`.
