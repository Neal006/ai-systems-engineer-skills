---
name: incident
description: Triage an AI system incident from traces and versions, rank causes, draft a postmortem and propose regression cases
argument-hint: "<description or trace id>"
---

# Operate Incident

Work an incident from the evidence: what changed, where the first wrong step was, how bad it is and what to add so it cannot silently return. The command diagnoses and drafts. It never changes production: no flag flips, rollbacks, deploys or messages. It tells the owner which containment steps to take.

**Incident:** `$ARGUMENTS`

## Mode

Read `${CLAUDE_PLUGIN_ROOT}/references/unattended.md` before Step 1.

- **Attended:** confirm the severity at the checkpoint in Step 2.
- **Unattended:** diagnose and draft only; end with `DONE` or `PARTIAL: <what remains>`.
- **Neither:** take the wrong-session stop before Step 2.

## Step 1: Load context

Load the `ai-failure-debugger` skill with the Skill tool, and `ai-observability-engineer`. Read `ai/system-description.md`, the runbook named in it and the latest release note. Create `ai/incidents/<id>/` where `<id>` is `I-<year>-<month>-<nn>`.

## Step 2: Triage

Collect from the arguments and the files you can read: when it started, who is affected, what the symptom is, and the versions in play (release, prompt, model, index, tool schemas, guardrail rules). Rate the severity with `${CLAUDE_PLUGIN_ROOT}/references/severity.md`.

**Checkpoint (attended):** show the severity and the first containment options from the runbook, such as a flag to turn off or a version to roll back to. State them as steps for the owner. Ask the owner to confirm the severity.

For a Critical incident (other users' data exposed, an unapproved irreversible action, unsafe output to users), write the containment advice at the top of the output before any analysis.

## Step 3: Find the first wrong step

Start one `trace-analyst` agent. Its brief names the traces, logs and failed cases available, the failure taxonomy in `skills/ai-failure-debugger/references/failure-taxonomy.md`, the bisecting guide `skills/ai-failure-debugger/references/bisecting-changes.md` and the output path `ai/incidents/<id>/analysis.md`. It tags the first wrong step of each failure, ranks causes by frequency times severity, and lists the changes between the last good and first bad release.

## Step 4: Draft the outputs

1. Fill `${CLAUDE_PLUGIN_ROOT}/references/templates/postmortem.md` into `ai/incidents/<id>/postmortem.md`. Keep it blameless. Mark every claim `confirmed` or `hypothesis`.
2. Write one regression case per confirmed failure into `ai/incidents/<id>/regression-cases.jsonl`, with personal data redacted and a code check where possible.
3. List actions as fix, test, monitor, process or doc, each with a proposed owner. The owner assigns dates.

## Step 5: Report

Print the severity, the top cause with evidence, the suspected change and the containment steps already stated. Print what is not known yet and which check would settle it.

## Next steps

After containment, run `eval:create` for the fix and `build:execute`, then `review:run`. Add the regression cases to the suite before the fix ships.
