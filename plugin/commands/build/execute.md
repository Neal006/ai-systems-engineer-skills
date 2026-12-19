---
name: execute
description: Implement one change against its eval, keeping baseline versus candidate evidence and stopping after three failed iterations
argument-hint: "<change-id>"
---

# Build Execute

Implement one change. The eval written in `eval:create` decides when the work is done: the candidate must beat or match the baseline under the gate rules, with the evidence kept. The changes stay uncommitted, and this command never commits, deploys or touches production.

**Change:** `$ARGUMENTS`

## Mode

Read `${CLAUDE_PLUGIN_ROOT}/references/unattended.md` before Step 1.

- **Attended:** stop at the checkpoints marked below.
- **Unattended:** never ask; stop a stuck change with `BLOCKED:` after the iteration limit.
- **Neither:** take the wrong-session stop in `unattended.md` before the first checkpoint.

## Step 1: Load the plan

Read `ai/changes/<id>/design.md`, `eval-plan.md`, `evals/<feature>/gates.yaml` and `results/baseline.json`. Stop and report when any is missing: run the earlier command. Check that the working tree has no changes outside `ai/` and `evals/`; otherwise stop and say which files.

Load the skills the design names. Always load `eval-engineer`. Add `prompt-context-engineer`, `rag-systems-engineer`, `agent-harness-engineer`, `tool-and-mcp-engineer`, `llm-gateway-engineer` or `ai-data-engineer` only when the change touches that area.

## Step 2: Plan the smallest change

Write the intended change in `ai/changes/<id>/build/log.md` first: files to touch, the behavior expected to move, and the metric expected to move. **Checkpoint (attended):** show it and wait for the owner's go-ahead. Unattended: proceed.

## Step 3: Iterate

Repeat up to three times:

1. Make one focused change (a prompt edit, a retrieval setting, a tool schema, a guardrail rule). Version it: prompts live in files with a version, models use dated ids, nothing reads secrets from prompts.
2. Run the smoke eval, then the standard eval, with an `eval-runner` agent writing `results/candidate-<n>.jsonl` and `.json`.
3. Compare with the baseline:

```bash
python3 "${CLAUDE_PLUGIN_ROOT}/runtime/aisecheck.py" compare ai/changes/<id>/results/baseline.jsonl ai/changes/<id>/results/candidate-<n>.jsonl --metric <primary-metric>
```

4. Append to `build/log.md`: the iteration number, what changed, the guardrail results, the compare verdict and interval, cost and latency against budget.

Stop iterating when the gates pass (primary not worse than the allowed margin, guardrails hold, budgets hold). Do not tune on the held-out set; tune on dev cases only.

After the third failed iteration, leave the files as they are, write the best candidate and its result in `build/log.md`, and end with `BLOCKED: build:execute stopped after 3 failed iterations on <id> (see build/log.md)`. Never reset or delete the owner's files.

## Step 4: Check assumptions

When the code or data shows that a spec or design assumption is wrong, add the finding to `ai/assumptions.md` as `refuted` with the evidence and tell the owner. Do not work around it silently.

## Step 5: Verify independently

Start one `verifier` agent. Its brief lists the claims you intend to make (improvement, cost, latency, no regression) and the commands and runs behind them. Resolve every `not confirmed` before Step 6.

## Step 6: Summary

Print the change id, files changed, baseline versus candidate with intervals, the guardrail table, budget use, iterations used, assumptions touched and any deviation from the design. Propose a commit message whose last line is `Change: <id>`; do not add any other trailer, and do not commit.

## Next steps

Run `review:run <change-id>`.
