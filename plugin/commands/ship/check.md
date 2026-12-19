---
name: check
description: Run the launch readiness review for a change, verify each row against evidence and recommend ready or not ready without deploying
argument-hint: "<change-id>"
---

# Ship Check

Gather the evidence for a release and fill the readiness review. The command recommends a result and leaves the sign-off to the owner and an independent reviewer. It never deploys, flips flags, merges or messages anyone.

**Change:** `$ARGUMENTS`

## Mode

Read `${CLAUDE_PLUGIN_ROOT}/references/unattended.md` before Step 1.

- **Attended:** show the review at the checkpoint in Step 4.
- **Unattended:** prepare the review and end with `BLOCKED: ship:check needs the owner's sign-off`, or with `BLOCKED: <reason>` when a blocking row fails.
- **Neither:** take the wrong-session stop before Step 4.

## Step 1: Collect

Load the `ai-release-engineer` skill with the Skill tool, and `guardrails-governance-engineer` when the risk tier is T2 or higher. Read the change's brief, design, eval plan, results, `review/report.md` and `review/redteam-report.md`. Read the rollout plan in the design and `evals/<feature>/gates.yaml`. When the review or red-team report is missing for a change class C2 or higher, stop: run `review:run` or `review:redteam`.

## Step 2: Recheck the numbers

Start one `verifier` agent to rerun the release eval and the gate comparison and to confirm that the versions in the release note match the versions in the code (prompt, model, index, tool schemas, guardrail rules). It writes `ai/changes/<id>/ship/verification.md`.

Run the static checks once more:

```bash
python3 "${CLAUDE_PLUGIN_ROOT}/runtime/aisecheck.py" check --path . --fail-on error
```

## Step 3: Fill the review

Fill `${CLAUDE_PLUGIN_ROOT}/references/templates/readiness.md` into `ai/changes/<id>/ship/readiness.md`. For each row, write the answer and the evidence (a run id, a file path, a date). A row without evidence is `no`. List open findings with their severity. Critical findings cannot be accepted.

Write the recommendation:

- `ready`: every row is yes and no High finding is open
- `ready with accepted risks`: High or Medium findings are open, each with an owner and an expiry
- `not ready`: a Critical finding is open, a gate failed, or a row has no evidence

Also fill the system card from `${CLAUDE_PLUGIN_ROOT}/references/templates/system-card.md` as `ai/system-card.md` when the change alters behavior users can see.

## Step 4: Sign-off

**Checkpoint (attended):** show the recommendation, the failed rows and the open findings. Ask the owner to sign, to ask for changes or to stop. The independent reviewer signs separately; the owner who built the change cannot be that reviewer.

## Step 5: Report

Print the recommendation, the rollout stages from the design, the rollback triggers and who owns them. Print `Nothing was deployed.`

## Next steps

On sign-off, the release owner runs the staged rollout from the plan. After release, `operate:incident` handles failures.
