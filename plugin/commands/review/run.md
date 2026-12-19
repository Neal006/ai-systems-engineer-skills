---
name: run
description: Review a finished change with deterministic checks, anchored graders and an independent verifier, and report findings by severity
argument-hint: "<change-id>"
---

# Review Run

Review one change before it ships. Deterministic checks run first, then graders score the change against the written anchors, and a verifier rechecks the author's claims. The command reports findings and proposes fixes; it edits nothing under review.

**Change:** `$ARGUMENTS`

## Mode

Read `${CLAUDE_PLUGIN_ROOT}/references/unattended.md` before Step 1.

- **Attended:** show the findings table in Step 5 and ask which fixes to apply next.
- **Unattended:** run every step and end with `DONE`, or `BLOCKED:` when a Critical finding exists.
- **Neither:** take the wrong-session stop before Step 5.

## Step 1: Find the evidence

Read `ai/changes/<id>/brief.md`, `design.md`, `eval-plan.md`, `build/log.md` and the result files. Find the merge base with the main branch and compute the diff: `git diff <merge-base>...HEAD`. Stop and report when the build log or the candidate results are missing: run `build:execute`.

## Step 2: Deterministic checks

```bash
mkdir -p ai/changes/<id>/review
python3 "${CLAUDE_PLUGIN_ROOT}/runtime/aisecheck.py" check --path . --fail-on never --json > ai/changes/<id>/review/check.json
```

Every `error` finding becomes a finding in the report. The graders read this file so they never re-judge what a check already decided.

## Step 3: Score the anchors

Start two `grader` agents, one after the other:

| Agent | Items | Output |
|-------|-------|--------|
| Change grader | A01 to A12 (`${CLAUDE_PLUGIN_ROOT}/references/review/anchors/a01.md` to `a12.md`) | `ai/changes/<id>/review/judgment-change.md` |
| Docs grader | D01 to D03 (`d01.md` to `d03.md`) | `ai/changes/<id>/review/judgment-docs.md` |

Each brief names `${CLAUDE_PLUGIN_ROOT}/references/review/judgment.md` as its procedure and the skills `eval-engineer`, `ai-release-engineer` and `ai-security-engineer`. Give the graders the diff and result paths only. Do not give them the author's summary or commit messages.

## Step 4: Verify the claims

Start one `verifier` agent with the claims from the brief, the build log and any release note text. It writes `ai/changes/<id>/review/verification.md`.

## Step 5: Report

Collect every 0 score, every `error` from the checks and every `not confirmed` claim. Turn each into a finding with a severity from `${CLAUDE_PLUGIN_ROOT}/references/severity.md`, evidence, the smallest fix and how to verify it. Write `ai/changes/<id>/review/report.md` with:

1. A findings table sorted by severity
2. The anchor table with scores and status (`flag-only` or `gating`)
3. Claims confirmed and not confirmed
4. The overall result: the highest severity present

A `flag-only` score of 0 is listed but does not block. A `gating` 0, or any Critical finding, blocks and is stated as such.

**Checkpoint (attended):** show the table and ask which fixes to apply, which to accept as risks (not Critical) and which to defer.

## Next steps

Fix findings with `build:execute <change-id>`, rerun `review:run`, then run `review:redteam <change-id>` for any change that touches tools, retrieval or untrusted content, and `ship:check <change-id>` when review is clean.
