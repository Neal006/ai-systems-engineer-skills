# Workflows and Loops

A **workflow** is control flow written in code with model calls as steps. An **agent** is a loop where the model chooses the next action. Workflows are cheaper, faster and easier to test. Use an agent only where the path cannot be known in advance.

## Decision

| Question | Workflow | Agent |
|----------|----------|-------|
| Can you list the steps in order, with branches? | Yes | No |
| Does the number of steps depend on intermediate results? | No | Yes |
| Is the cost of a wrong step high and hard to undo? | Prefer workflow | Only with approvals |
| Must latency be predictable? | Workflow | Loop length varies |
| Can the task be verified from outside state? | Either | Required |

## Workflow patterns

| Pattern | Shape | Example |
|---------|-------|---------|
| Prompt chain | A, then B, then C, with checks between steps | Extract fields, validate, draft email |
| Routing | Classify input, send to a specialized path | Support ticket to billing or technical flow |
| Parallelization | Run independent calls at once, then merge | Check several policies in parallel; vote on a decision |
| Orchestrator-workers | A planner splits the task; workers do parts | Multi-file change: plan, then edit each file |
| Evaluator-optimizer | Generate, critique, revise, with a stop rule | Draft and refine a report to a rubric |

Each pattern is testable step by step. Prefer these before a free loop.

## Basic agent loop

```python
def run_agent(goal, tools, model, budget, state_store):
    state = state_store.load_or_create(goal)
    while not state.done:
        if budget.exhausted(state):
            return finish(state, status="partial", reason="budget")
        action = model.decide(goal, state.summary(), tools.specs())     # one model call
        if action.kind == "final":
            return finish(state, status="done", result=action.result)
        if state.is_repeat(action):                                      # same call, same args
            return finish(state, status="escalated", reason="no progress")
        result = tools.execute(action, run_id=state.run_id)              # permission + idempotency inside
        state.record(action, result)                                     # persist before next step
        state_store.save(state)
```

The loop stays small. Everything that matters (budgets, permissions, repeat detection, persistence) lives outside the model.

## Planning

| Approach | Use when | Risk |
|----------|----------|------|
| No explicit plan (ReAct style: think, act, observe) | Short tasks, high uncertainty | Drift, myopic steps |
| Plan first, then execute | Long tasks with clear subtasks | A bad plan persists; allow re-plan on failure |
| Plan as a checklist in state | Tasks you need to monitor | The agent may tick items without doing them; verify |
| Human-approved plan | High-risk tasks | Adds latency; strong control |

When the plan changes, record why. Verify each checklist item from state.

## Stop conditions

Define these before building, and enforce them in code:

1. Goal check passes (an external verifier, not the model's claim).
2. Step limit reached.
3. Time limit reached.
4. Spend or token limit reached.
5. Same action repeated with the same arguments (or the same two actions alternating).
6. Tool failure twice in a row on the same tool.
7. Approval denied or timed out.
8. User cancel or kill switch.

On every stop, return status, what was done, what remains and the evidence.

## Making loops reliable

| Technique | Effect |
|-----------|--------|
| Clear tool descriptions and strict schemas | Fewer wrong calls |
| Concise tool results | Less context bloat |
| Error messages written for the model ("Missing field X; call get_customer first") | Faster recovery |
| Small tool set per step | Better tool choice |
| Intermediate verification (run tests, read back state) | Catches errors early |
| Summaries of progress in state | Keeps long runs coherent |
| Limit on retries per tool | Stops thrash |

## When not to use an agent

- A single call with retrieval would do.
- The "agent" always follows the same five steps; write them in code.
- No one can define how to check success.
- Actions are irreversible and approvals are not possible.

## Eval hooks

Record each run as a trajectory: ordered steps, tool calls, results, cost, outcome. The eval set stores tasks with an automatic success check. Report success rate with an interval, median and p95 steps, and cost per success.
