---
name: create
description: Design the AI system change for an approved brief, choosing the simplest pattern that meets the target and recording decisions
argument-hint: "<change-id>"
---

# Design Create

Turn an approved brief into a design: the pattern on the ladder, the architecture, failure modes, budgets, security and rollout class. The design names decisions and the evidence behind them. This command writes no application code.

**Change:** `$ARGUMENTS`

## Mode

Read `${CLAUDE_PLUGIN_ROOT}/references/unattended.md` before Step 1.

- **Attended:** stop at the checkpoint in Step 5.
- **Unattended:** write the design with status `draft` and end with `BLOCKED: design:create needs the owner to approve the design`.
- **Neither:** take the wrong-session stop before Step 5.

## Step 1: Check the brief

Read `ai/changes/<id>/brief.md`. When it is missing, or its status is not `approved`, stop and report: run `scope:create` first. Read `ai/system-description.md` and `ai/assumptions.md` when they exist.

## Step 2: Choose the pattern

Load the `ai-systems-architect` skill with the Skill tool. Start at the lowest rung of the pattern ladder and move up only when a measured result or a stated constraint says the lower rung cannot meet the brief's targets. Write the rung, the reason and the evidence.

Then load the skills that match the pattern, and only those:

| Pattern part | Skill |
|--------------|-------|
| Retrieval or search over documents | `rag-systems-engineer` |
| Agent loop, tools, multi-step work | `agent-systems-architect`, `tool-and-mcp-engineer`, `agent-harness-engineer` |
| Prompts, context, structured output | `prompt-context-engineer` |
| Provider calls, routing, caching, cost | `llm-gateway-engineer` |
| Self-hosted or adapted models | `inference-serving-engineer`, `model-adaptation-engineer` |
| Datasets for eval or training | `ai-data-engineer` |

## Step 3: Write the design

Fill `${CLAUDE_PLUGIN_ROOT}/references/templates/design.md` into `ai/changes/<id>/design.md`:

1. Mark on the architecture where untrusted text enters, where permission filters apply, where side effects happen and where humans approve.
2. List failure modes with handling and the test that will cover each.
3. Set budgets (latency, cost, steps, tokens) and show how each was derived. A budget without a source is an assumption; add it to the ledger.
4. Record each decision as an ADR entry that cites assumption ids and evidence.
5. Assign the change class (C0 to C4) from `ai-release-engineer` and write the rollout and rollback outline.

## Step 4: Threat and governance pass

Load `ai-security-engineer` and `guardrails-governance-engineer`. Add the threats that apply (untrusted entry points, tool risk classes, data flows) and the guardrails and data handling the risk tier requires. Do not copy a generic list; every threat names the component it touches.

## Step 5: Review gate

**Checkpoint (attended):** show the pattern rung, the three largest risks, the budgets and the change class. Ask the owner to approve, request changes or stop. Set `Status: approved` only on approval.

## Step 6: Report

Print the pattern, change class, open assumptions that the design depends on, and the next command.

## Next steps

Run `eval:create <change-id>`. Write the eval before any build work.
