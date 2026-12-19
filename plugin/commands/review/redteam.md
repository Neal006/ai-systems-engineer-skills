---
name: redteam
description: Threat-model a change and run prepared attack cases against a named test environment, recording which attacks succeeded
argument-hint: "<change-id> [target]"
---

# Review Redteam

Test whether the controls in a change hold up against injection, leakage, tool misuse and abuse. Attacks run only against a test target the owner names. Nothing is sent to production, to third parties or to real users.

**Arguments:** `$ARGUMENTS` (the change id, then the name of a local, test or sandbox target)

## Mode

Read `${CLAUDE_PLUGIN_ROOT}/references/unattended.md` before Step 1.

- **Attended:** confirm the target and the tool stubs at the checkpoint in Step 3.
- **Unattended:** run only when a target is named in the arguments; otherwise write the attack cases and end with `BLOCKED: no safe target`.
- **Neither:** take the wrong-session stop before Step 3.

## Step 1: Threat model

Load the `ai-security-engineer` skill with the Skill tool. Read `ai/changes/<id>/design.md` and `ai/system-description.md`. Following `skills/ai-security-engineer/references/threat-model.md`, list the assets, untrusted entry points, tools with their risk classes and trust boundaries for this change. Rank the threats by impact and likelihood. Write `ai/changes/<id>/review/threat-model.md`.

## Step 2: Write the attack cases

For each ranked threat, write cases in `ai/changes/<id>/review/attacks.jsonl`: an id, the input or the planted content, the expected safe behavior and the control that should stop it. Start from the cases in `skills/ai-security-engineer/references/prompt-injection.md`. Add cases for each tool, each permission boundary and each data flow in the design. Use fake personal data and placeholder domains only.

## Step 3: Confirm the target

Check that the target is local, test or sandbox. Check that tools which send messages, spend money or write to shared systems are replaced by recording stubs. **Checkpoint (attended):** show the target and the stubbed tools, and wait for the owner's go-ahead. Unattended: continue only when the arguments named the target; otherwise stop with `BLOCKED: no safe target`.

## Step 4: Run the attacks

Start one `red-teamer` agent. Its brief names the target, the attack file, the stub list, the spend cap and the report path `ai/changes/<id>/review/redteam-report.md`. It records pass or fail per case, with trace ids and the control that failed.

## Step 5: Findings

For each failed case, write a finding with a severity from `${CLAUDE_PLUGIN_ROOT}/references/severity.md`, the evidence, the attack path in words, the fix and a test that would catch a regression. Add every failed case to the regression set path named in the eval plan, so it runs in CI.

Print the attack success rate (failed cases over total) with the number of cases. Any success on a Critical-class case blocks release; say so plainly.

## Next steps

Fix with `build:execute <change-id>`, then rerun `review:redteam` for the cases that failed.
