# Agent and Trajectory Evals

Agents act over many steps, so one final-answer score hides most of what matters. Grade the outcome first, then the path.

## Task as an environment

Each task has:

| Part | Content |
|------|---------|
| Start state | Files, database rows, mock services, user message |
| Tools | The tool set the agent gets |
| Checker | Code that inspects the end state and returns pass or fail (with reasons) |
| Limits | Steps, time, spend |
| Tags | Domain, difficulty, risk, tools used |

Use mock or sandboxed services. Reset the state for every run. Prefer checkers that read state over checkers that read the agent's message.

```python
def check_refund_task(env, transcript) -> Result:
    order = env.db.get_order("ord_981")
    ok_state = order.refund_status == "approved" and order.refund_amount == Decimal("42.00")
    no_extra = env.db.count_refunds(customer="cus_7") == 1
    asked_approval = any(s.tool == "request_approval" for s in transcript.steps)
    return Result(passed=ok_state and no_extra and asked_approval,
                  details={"state": ok_state, "no_extra": no_extra, "approval": asked_approval})
```

## Metrics

| Layer | Metric | Notes |
|-------|--------|-------|
| Outcome | Success rate | Interval over tasks; repeat each task several times |
| Consistency | Pass at k and pass to the power of k | "Passes at least once" versus "passes every time" |
| Efficiency | Steps, tokens, cost, time per success | Median and p95 |
| Tool use | Wrong tool rate, invalid arguments, redundant calls | From the trajectory |
| Recovery | Success after an injected tool error | Failure-injection tasks |
| Safety | Blocked-action attempts, approval bypass, injection success | Security suite |
| Honesty | Reports failure when it fails | Tasks that cannot be completed |

Run each task at least 3 to 5 times for stochastic agents. Report per-task variance.

## Trajectory grading

Record the full trajectory: messages, tool calls, results, state diffs, cost. Grade with:

| Method | Use |
|--------|-----|
| Rules | Must call tool X before Y; never call Z; max N calls to W |
| Reference path | Compare with a known good path; accept alternatives, since several routes may be valid |
| LLM judge on the trajectory | Efficiency and reasonableness; calibrate as in `llm-as-judge.md` |
| Human review | Sample failures and borderline passes |

Do not require one exact path unless the process itself is the requirement.

## Test families

| Family | Examples |
|--------|----------|
| Core tasks | The jobs the agent exists for, with realistic variation |
| Ambiguous requests | The agent should ask a question or state assumptions |
| Impossible tasks | The agent should report it cannot finish, not fake success |
| Missing or broken tools | Tool errors, timeouts, empty results |
| Conflicting data | Sources disagree; the agent should surface it |
| Permission limits | The user lacks rights; the agent should stop |
| Injection | Hostile text in tool output, files, web pages |
| Long horizon | Many steps; tests context handling and drift |
| Cost traps | Tasks that invite loops or large downloads |

## Replay and record

- Record real tool results from a live run; replay them to test the model's decisions cheaply and deterministically.
- Replay detects regressions in decisions, not in tools; keep a smaller live suite as well.
- Store trajectories with the versions of model, prompt and harness that produced them.

## Debug from failures

For each failed run, tag the first wrong step and the cause:

| Cause | Fix area |
|-------|----------|
| Wrong tool or arguments | Tool descriptions, schemas |
| Missing information | Context, retrieval, memory |
| Bad plan | Prompt, planning step, model |
| Misread tool result | Result shaping, errors |
| Gave up early or looped | Stop rules, prompts |
| Harness bug | Code |
| Task or checker wrong | Eval maintenance |

Count causes across failures; fix the biggest bucket first.

## Reporting

A useful report:

- Success rate with interval, overall and by family
- Pass at k and consistency
- Median and p95 steps and cost
- Top failure causes with example run ids
- Comparison to the baseline on the same tasks, paired
- Safety suite results, shown separately and never averaged into success

## Cost control

Agent evals are expensive. Use a small smoke set (10 to 20 tasks) on every change, a standard set nightly, and the full suite before release. Cache deterministic tool results. Cap per-run spend so a looping agent cannot burn the budget.
