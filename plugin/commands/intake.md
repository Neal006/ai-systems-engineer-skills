---
name: intake
description: Document an existing AI system from its code into a cited system description, an observations list and an assumption ledger
argument-hint: "[area]"
---

# Intake

Read an existing AI system and write down what it does, with evidence. Intake records facts and sorts observations; it changes no code, prompt, eval or config.

**Area (optional):** `$ARGUMENTS`. One of `models`, `retrieval`, `agents`, `safety`, `evals-ops`. Without it, all five areas run.

## Mode

Read `${CLAUDE_PLUGIN_ROOT}/references/unattended.md` before Step 1.

- **Attended:** stop at the checkpoints marked below.
- **Unattended:** record open questions instead of asking, and end with `DONE` or `PARTIAL: <what remains>`.
- **Neither:** take the wrong-session stop in `unattended.md` before the first checkpoint.

## Step 1: Inventory

Run the deterministic scan and keep its output:

```bash
python3 "${CLAUDE_PLUGIN_ROOT}/runtime/aisecheck.py" scan --path . --json
```

From the result, list the entry points, model calls, prompt files, tool definitions, retrieval code, eval paths and MCP servers the scan found. The scan is a map, not the truth; the readers confirm each item in code.

## Step 2: Read each area

For each area in scope, start one `system-reader` agent. Its brief names:

- the section of `${CLAUDE_PLUGIN_ROOT}/references/intake/checklist.md` for the area (models: section 3; retrieval: section 4; agents: section 5; safety: section 6; evals-ops: sections 7 and 8)
- the output file `ai/observations/<area>.md`
- the skills to load: `ai-systems-architect` for every area, plus `rag-systems-engineer` (retrieval), `agent-systems-architect` and `tool-and-mcp-engineer` (agents), `ai-security-engineer` and `guardrails-governance-engineer` (safety), `eval-engineer` and `ai-observability-engineer` (evals-ops)

Run the agents one after another so each can build on the files already written. Read each report's last line (`Skills loaded: ...`) and rerun an area whose named skills were not loaded.

## Step 3: Write the system description

Fill `${CLAUDE_PLUGIN_ROOT}/references/templates/system-description.md` into `ai/system-description.md` from the observation files. Every statement keeps its `path::symbol` citation. A statement without evidence is written as `unverified`. Take the risk tier and owner from existing docs; when none exist, write `unknown` and add an open question.

**Checkpoint (attended):** show the description's risk tier, owner and the list of `unverified` statements, and ask the owner to fill or confirm them. Unattended: leave them as written.

## Step 4: Sort the observations

Merge the area files into `ai/observations.md`. Classify each entry as `defect`, `intended`, `debt` or `open question`. A defect needs evidence that the code contradicts its own stated purpose or a rule in `references/severity.md`; anything weaker is `open question` or `debt`. Give each defect a severity.

Then run the static checks and keep the result next to the description:

```bash
python3 "${CLAUDE_PLUGIN_ROOT}/runtime/aisecheck.py" check --path . --fail-on never --json > ai/intake-check.json
```

## Step 5: Record assumptions

Add each unstated dependency you found (a data freshness promise, a language mix, a provider behavior) to `ai/assumptions.md` using the fields in `${CLAUDE_PLUGIN_ROOT}/references/assumptions.md`.

## Step 6: Report

Print the counts: files read, defects by severity, debt, open questions, unverified statements, assumptions added. Name the three highest-severity defects with their evidence. End with the status line from `unattended.md`.

## Next steps

Run `scope:create` for the first change, or fix the Critical and High defects first.
