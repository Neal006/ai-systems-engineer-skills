---
name: create
description: Write the eval for a change before building it, and record a measured baseline that shows what the change must improve
argument-hint: "<change-id>"
---

# Eval Create

Write the measurement first. This is the AI counterpart of writing the failing test: the eval and its gates exist, and the baseline run shows the system failing where the change should help. This command changes no application code.

**Change:** `$ARGUMENTS`

## Mode

Read `${CLAUDE_PLUGIN_ROOT}/references/unattended.md` before Step 1.

- **Attended:** stop at the checkpoint in Step 5.
- **Unattended:** run every step, stay inside the spend cap, and end with `DONE`, `PARTIAL: <what remains>` or `BLOCKED: <reason>`.
- **Neither:** take the wrong-session stop before the first checkpoint.

## Step 1: Load the plan

Read `ai/changes/<id>/brief.md` and `design.md`. Both must be approved; when either is not, stop and report which command to run. Load the `eval-engineer` skill with the Skill tool, and `ai-data-engineer` when the dataset must be built or labeled.

## Step 2: Write the eval plan

Fill `${CLAUDE_PLUGIN_ROOT}/references/templates/eval-plan.md` into `ai/changes/<id>/eval-plan.md`. Take criteria and targets from the brief. Pick the cheapest reliable check for each criterion (code check first, judge last). Compute the size needed:

```bash
python3 "${CLAUDE_PLUGIN_ROOT}/runtime/aisecheck.py" sample-size --baseline <baseline-rate> --delta <target-gain>
```

When the available cases fall short, say so in the plan under known gaps and report slice results as indicative.

## Step 3: Write cases, graders and gates

Start one `eval-writer` agent. Its brief names the eval plan, the output paths under `evals/<feature>/` (cases as JSONL with an `id` field, graders, `gates.yaml`) and the skills `eval-engineer` and `ai-data-engineer`. It must cover typical, hard, edge, negative and adversarial cases, keep a held-out split that no prompt or example uses, and write thresholds before any result exists.

## Step 4: Run the baseline

Start one `eval-runner` agent. Its brief names the cases, the current system (or the non-AI baseline when the feature is new), the spend cap and the result path `ai/changes/<id>/results/baseline.json`. The result file holds the dataset version, the system versions, metrics with intervals and slice results, and a per-case file `baseline.jsonl`.

Then run the deterministic checks:

```bash
python3 "${CLAUDE_PLUGIN_ROOT}/runtime/aisecheck.py" check --path . --only eval-artifacts --only baseline-valid --fail-on never
```

Fix every `error` finding in the files you wrote.

## Step 5: Confirm the target is reachable

Compare the baseline with the brief's target. Print `BASELINE: <n> cases, <metric> <value> [<interval>], target <value>`.

- When the baseline already meets the target, report it: the change may not be needed. **Checkpoint (attended):** ask the owner whether to continue. Unattended: end with `BLOCKED: baseline already meets the target`.
- When the baseline fails the target in the way the brief describes, continue.
- When it fails in a different way, record the new failure type in the plan and tell the owner.

## Step 6: Report

Print the dataset size and slices, the leakage check result, judge calibration status (`uncalibrated` when no report exists), the baseline result, and the gate rules. Leave the files uncommitted.

## Next steps

Run `build:execute <change-id>`.
