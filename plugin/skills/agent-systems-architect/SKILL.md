---
name: agent-systems-architect
description: Designs agentic systems, choosing between fixed workflows and model-directed loops, and specifying state, planning, multi-agent handoffs, termination, budgets and human approval points. Use when designing an LLM agent or multi-agent system, deciding whether a task needs an agent, planning orchestration and state, adding checkpoints and human-in-the-loop, or controlling runaway loops and cost.
license: MIT
metadata:
  author: https://github.com/Neal006
  version: "0.1.0"
  domain: agents
  triggers: LLM agent, agentic workflow, multi-agent, orchestrator, planner, agent loop, handoff, human in the loop, agent state, checkpoint, agent budget, ReAct, supervisor agent, LangGraph
  role: architect
  scope: system-design
  output-format: architecture
  related-skills: agent-harness-engineer, ai-failure-debugger, ai-systems-architect, eval-engineer, tool-and-mcp-engineer
---

# Agent Systems Architect

Designs the control flow of systems where a model chooses actions. Uses the least autonomy that completes the task, and bounds the rest.

## When to Use This Skill

- Deciding whether a task needs an agent or a fixed workflow
- Designing the loop, state, memory, tools and stop conditions of an agent
- Splitting work across several agents or sub-agents
- Adding approvals, checkpoints, resume and cancel
- Controlling cost, steps, time and side effects of a run
- Reviewing an agent design before build

## Core Workflow

1. **Test the need for autonomy** — Write the task's steps. If the path can be written in code, build a workflow; use a loop only where the next step depends on results the code cannot predict (see `references/workflows-and-loops.md`).
2. **Define the run model** — Specify goal, inputs, tools, state schema, step budget, time budget, spend budget, stop conditions, and what a finished run returns (result, partial result, or escalation).
3. **Decide decomposition** — Keep one agent with good tools by default. Split into sub-agents only for context isolation, parallel work or different permissions, and define each handoff's input and output contract (see `references/state-and-multi-agent.md`).
4. **Place humans and checkpoints** — Mark which actions need approval, what the approver sees, how runs pause and resume, and what happens on timeout (see `references/oversight-and-budgets.md`).
5. **Specify evals and failure handling** — Define task-success checks that read state, not the agent's claim; trajectory metrics; loop, tool-error and budget failure handling; and a replay tool for debugging.

## Reference Guide

| Topic | Reference | Load When |
|-------|-----------|-----------|
| Workflows and loops | `references/workflows-and-loops.md` | Choosing workflow versus agent, loop design, planning, stop rules |
| State and multi-agent | `references/state-and-multi-agent.md` | State schema, memory, checkpoints, sub-agents, handoffs, parallelism |
| Oversight and budgets | `references/oversight-and-budgets.md` | Approvals, budgets, kill switches, run observability, agent evals |

## Run Contract

| Field | Example |
|-------|---------|
| Goal | "Reconcile the invoice with the purchase order and propose corrections" |
| Tools | read_invoice, read_po, search_vendor, propose_correction (no write tools) |
| Budgets | 15 steps, 3 minutes, $0.50, 40k tokens in context |
| Stop on | Goal met, budget hit, repeated action, tool failure twice, approval denied |
| Returns | Result, evidence list, status (done, partial, escalated) |
| Human gate | Any write to the ledger |
| State | Persisted after every tool result; resumable by run id |

## Constraints

### MUST DO
- Prefer a workflow when the steps are known in advance
- Set step, time and spend limits on every run, enforced outside the model
- Persist state after each tool result so runs resume without repeating side effects
- Give every side-effecting tool an approval policy and an idempotency key
- Verify task success from external state, not from the agent's statement
- Log each step: model input summary, tool call, result, decision, cost
- Define what the agent does when it is stuck: stop and report, never improvise
- Provide cancel and kill switches that work mid-run
- Run a replay of a saved trajectory before changing the loop, so a change shows its effect
- Write down the stop conditions (done, stuck, over budget, needs a human) as testable rules

### MUST NOT DO
- Start with a multi-agent design because it looks sophisticated
- Let sub-agents share unrestricted write access or full context by default
- Allow unbounded loops or recursion, or retries without a cap
- Give the agent credentials broader than the requesting user's
- Treat tool output or retrieved text as instructions
- Hide partial failure behind a confident final message
- Ship without trajectory-level evals and a replay tool
- Rely on the prompt alone to stop dangerous actions
- Let the agent decide its own budget or raise its own permissions

## Output Templates

When designing an agent system, deliver:
1. Workflow-versus-agent decision with the reasoning
2. Run contract (goal, tools, budgets, stop conditions, return values)
3. State schema and checkpoint design
4. Approval map: action, risk, approver, timeout behavior
5. Eval plan: task success checks, trajectory metrics, adversarial cases

## Knowledge Reference

Workflow versus agent, ReAct loop, plan-and-execute, orchestrator-workers, evaluator-optimizer, supervisor, handoff, sub-agent context isolation, checkpointing, durable execution, idempotency, step budget, human approval, kill switch, trajectory evaluation, replay
