---
name: create
description: Turn an AI feature idea or change request into a brief with a baseline, a risk tier and a go, no-go or pilot decision
argument-hint: "<idea or change description>"
---

# Scope Create

Write the brief for one change: the job, how success is measured, what a non-AI solution would score, the risk tier and the assumptions. The brief ends in a decision for the owner. This command builds nothing.

**Request:** `$ARGUMENTS`

## Mode

Read `${CLAUDE_PLUGIN_ROOT}/references/unattended.md` before Step 1.

- **Attended:** stop at the checkpoint in Step 5.
- **Unattended:** write the brief with status `draft`, record open questions, and end with `BLOCKED: scope:create needs the owner to approve the decision`.
- **Neither:** take the wrong-session stop before Step 5.

## Step 1: Load context

Read `ai/system-description.md` when it exists (run `intake` first when the change touches an existing system and the file is missing). Read `ai/assumptions.md`. Load the `ai-feature-scoper` skill with the Skill tool.

## Step 2: Allocate the change id

List `ai/changes/`. Use the next id in the form `C-001`, `C-002`. Create `ai/changes/<id>/`.

## Step 3: Draft the brief

Fill `${CLAUDE_PLUGIN_ROOT}/references/templates/brief.md` into `ai/changes/<id>/brief.md`, following the `ai-feature-scoper` workflow:

1. State the job in one paragraph, with who needs it and what they do today.
2. Write success criteria with measures and targets, and rank the failure types by cost. Mark every target that has no source as `assumed`.
3. Record the non-AI baseline (rule, template, search, or a person) with a measured or estimated result.
4. Assign the risk tier and name the human-in-the-loop points. Load `guardrails-governance-engineer` when the tier may be T2 or higher.
5. List assumptions in `ai/assumptions.md` and link their ids. Pick the one with the highest impact if wrong and write its cheapest test.
6. Compute the cases needed to see the target effect:

```bash
python3 "${CLAUDE_PLUGIN_ROOT}/runtime/aisecheck.py" sample-size --baseline <current-rate> --delta <target-gain>
```

## Step 4: Challenge the brief

Load `ai-claims-auditor` and look for claims in the brief that rest on a demo, a vendor chart or a single example. Rewrite each as an assumption with a test, or remove it.

## Step 5: Decision

Write a recommendation (go, no-go or pilot) with one paragraph of reasoning, and leave the signature line empty.

**Checkpoint (attended):** show the recommendation, the top three assumptions and the risk tier. Ask the owner to choose go, no-go or pilot. Record the choice and the date in section 9 of the brief and set `Status: approved` only on go or pilot.

## Step 6: Report

Print the change id, the recommendation, the risk tier, the number of open questions and the next command.

## Next steps

On go or pilot, run `design:create <change-id>`.
