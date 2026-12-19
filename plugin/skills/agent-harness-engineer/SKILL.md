---
name: agent-harness-engineer
description: Builds the runtime around an LLM agent, covering the loop controller, context assembly and compaction, sandboxed execution, permissions, memory, long-running and resumable tasks, and run observability. Use when implementing an agent runtime or harness, managing context windows in long tasks, sandboxing code or shell tools, adding checkpoints and resume, or debugging a harness that drifts, stalls or overspends.
license: MIT
metadata:
  author: https://github.com/Neal006
  version: "0.1.0"
  domain: agents
  triggers: agent harness, agent runtime, context compaction, context window management, sandbox, long-running agent, agent memory, checkpoint resume, subagent runtime, coding agent, shell tool, permission modes
  role: engineer
  scope: implementation
  output-format: code
  related-skills: agent-systems-architect, ai-security-engineer, prompt-context-engineer, tool-and-mcp-engineer
---

# Agent Harness Engineer

Builds the program that runs the model: it assembles context, executes tools safely, enforces limits and keeps long tasks on track. The model supplies judgment; the harness supplies discipline.

## When to Use This Skill

- Implementing or reviewing an agent runtime
- Long tasks that outgrow the context window
- Running code, shell or browser tools safely
- Pause, resume, cancel and recovery of runs
- Persistent memory and project instructions for an agent
- Agents that drift, loop, stall or burn budget

## Core Workflow

1. **Define the harness contract** — Specify inputs, tool set, limits (steps, time, tokens, spend), outputs and failure statuses. Keep the loop small and put policy in code outside the model.
2. **Build context assembly** — Construct each model call from a stable prefix (instructions, tool specs), a state summary and recent turns. Compact before the window fills, and offload bulky results to files or stores (see `references/context-and-compaction.md`).
3. **Add sandboxing and permissions** — Run tools in an isolated environment with least privilege, network and filesystem limits, and an approval path for risky actions (see `references/sandboxing-and-permissions.md`).
4. **Add durability** — Checkpoint after each tool result, make tools idempotent, store progress notes, and support resume and cancel (see `references/memory-and-long-tasks.md`).
5. **Instrument and test** — Trace every step, build a replay tool, and run a task suite that measures success, steps, cost and recovery from injected failures.

## Reference Guide

| Topic | Reference | Load When |
|-------|-----------|-----------|
| Context and compaction | `references/context-and-compaction.md` | Context budget, summaries, offloading, caching, sub-agent contexts |
| Sandboxing and permissions | `references/sandboxing-and-permissions.md` | Isolation, permission modes, network and file limits, approvals |
| Memory and long tasks | `references/memory-and-long-tasks.md` | Checkpoints, resume, progress files, memory stores, verification loops |

## Harness Skeleton

```python
@dataclass
class Limits:
    max_steps: int = 40
    max_seconds: int = 600
    max_usd: float = 1.00

class Harness:
    def __init__(self, model, tools, store, limits: Limits, policy):
        ...

    def run(self, run_id: str, goal: str) -> RunResult:
        state = self.store.load(run_id) or RunState.new(run_id, goal)
        while state.status == "running":
            stop = self.policy.should_stop(state, self.limits)       # budgets, repeats, cancel flag
            if stop:
                return self.finish(state, stop)
            ctx = build_context(state, self.tools.specs())           # prefix + summary + recent turns
            action = self.model.next_action(ctx)
            if action.is_final:
                return self.finish(state, self.verify(state, action))
            decision = self.policy.check(action, state)              # permissions, approvals
            result = self.tools.run(action, decision, sandbox=state.sandbox)
            state.add(action, result)
            self.store.save(state)                                   # checkpoint every step
            state = maybe_compact(state)
        return self.finish(state, state.status)
```

## Constraints

### MUST DO
- Enforce step, time and spend limits in code, not in the prompt
- Keep a stable prompt prefix so provider caching works
- Compact context before it fills, and keep key facts in structured state
- Run code and shell tools in a sandbox with the minimum rights needed
- Checkpoint after every tool result and make tool calls idempotent
- Verify completion with an external check before returning "done"
- Record a trace that can replay a run without calling live tools
- Test failure paths: tool errors, timeouts, crashes mid-step, hostile tool output

### MUST NOT DO
- Let the model decide its own limits or turn off its own checks
- Run agent-generated code on the host with the developer's credentials
- Store secrets in prompts, memory files or traces
- Compact by dropping the user's goal, constraints or open decisions
- Resume a crashed run by repeating side effects
- Trust the agent's own report of success
- Add sub-agents to hide a context problem you have not measured
- Leave long runs with no cancel path or progress signal

## Output Templates

When delivering a harness design or change:
1. Contract: limits, tools, statuses and verification checks
2. Context plan: token budget by section, compaction trigger and method
3. Sandbox and permission matrix
4. Durability design: checkpoint format, resume rules, idempotency
5. Test results on the task suite, with failure-injection cases

## Knowledge Reference

Agent loop, context window, compaction, context offloading, prompt caching, sub-agents, sandbox, container isolation, permission modes, approval, checkpoint, resume, progress file, long-term memory, project instructions file, replay, failure injection, verification loop
