# State and Multi-Agent Design

## State

State is the run's memory outside the model. Keep it explicit, typed and persisted.

```python
from pydantic import BaseModel, Field

class Step(BaseModel):
    n: int
    action: str
    args_hash: str
    result_summary: str
    cost_usd: float
    ok: bool

class RunState(BaseModel):
    run_id: str
    goal: str
    status: str = "running"            # running, done, partial, escalated, cancelled
    plan: list[str] = Field(default_factory=list)
    facts: dict[str, str] = Field(default_factory=dict)   # verified facts with sources
    steps: list[Step] = Field(default_factory=list)
    pending_approval: str | None = None
    spent_usd: float = 0.0
```

| Practice | Why |
|----------|-----|
| Persist after every tool result | Crash recovery; no repeated side effects |
| Store raw tool results separately and keep summaries in the prompt | Replay and audit without bloating context |
| Version the state schema | Resume old runs after a deploy |
| Keep verified facts apart from guesses | Prevents the model from building on errors |
| Use a durable execution tool or a job queue for long runs | Retries, timers, resume |

## Memory kinds

| Kind | Scope | Store | Notes |
|------|-------|-------|-------|
| Working context | One model call | The prompt | Rebuilt each step from state |
| Run state | One run | Database | Source of truth for the loop |
| Session memory | One conversation | Database | Summaries and key facts |
| Long-term memory | Across sessions | Database plus retrieval | Needs consent, retention and correction paths |

Long-term memory is user data. Provide view and delete controls, expiry, and tenant isolation. Treat memory content as untrusted when it came from tool output or other users.

## Single agent first

A single agent with a good tool set and context management is simpler to build, test and debug. Add structure only for a reason.

| Reason to split | Pattern | Cost |
|-----------------|---------|------|
| Context too large or noisy for one agent | Sub-agent with its own clean context returns a summary | Lost detail in the summary |
| Independent subtasks | Parallel workers | Merge logic, higher spend |
| Different permissions | Separate agents with separate tool sets | Handoff design |
| Different skills or models | Specialist agents | Routing quality |
| Independent review | A critic agent with fresh context | More calls; correlated errors if the same model |

## Multi-agent patterns

| Pattern | Description | Watch for |
|---------|-------------|-----------|
| Orchestrator and workers | One agent plans and delegates; workers return results | Orchestrator becomes a bottleneck; vague briefs |
| Pipeline | Agents in sequence, each with a contract | Error compounding |
| Router and specialists | Triage then hand off | Misrouting |
| Debate or review | Two agents critique each other | Cost; agreement without truth |
| Swarm or peer handoff | Agents pass control by rule | Loops and lost state |

## Handoff contract

Every handoff states:

| Field | Content |
|-------|---------|
| Brief | Goal, constraints, definition of done, and what not to do |
| Inputs | Exact data or ids; no hidden context assumptions |
| Tools | Which tools the worker may use |
| Budget | Steps, time, spend |
| Output format | Schema for the result, plus evidence and open questions |
| Failure reply | How to report "could not do it" |

A good brief is the single biggest lever on sub-agent quality. Write briefs as if for a new colleague with no memory of the conversation.

## Parallelism

- Run workers in parallel only when they touch independent resources.
- Give each worker its own state and budget; sum them for the parent budget.
- Merge deterministically: define how conflicts are resolved before running.
- Cap the fan-out.

## Failure handling

| Failure | Response |
|---------|----------|
| Worker returns invalid output | Validate; one retry; then fail the subtask with a reason |
| Worker exceeds budget | Cancel it; return a partial result |
| Two workers conflict | Escalate to the orchestrator rule or to a human |
| Parent crash | Resume from checkpoint; do not restart side effects |

## Observability

Trace each run as a tree: run, step, model call, tool call, with parent ids across agents. Track cost and latency per agent. Keep a replay tool that re-executes a run with recorded tool results.
