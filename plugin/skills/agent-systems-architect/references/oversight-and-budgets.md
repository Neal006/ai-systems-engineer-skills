# Oversight and Budgets

Autonomy is a budget: spend it where risk is low and verification is cheap. Everything else gets a human, a limit or a sandbox.

## Action risk map

| Class | Examples | Default policy |
|-------|----------|----------------|
| Read, no sensitive data | Search public docs, read a ticket | Allow |
| Read, sensitive | Customer records, HR data | Allow with the user's own permissions; log access |
| Write, reversible | Create a draft, add a label | Allow with undo and a log |
| Write, hard to reverse | Send email, post publicly, change a record | Require approval |
| High impact | Payments, deletes, deployments, permission changes | Require approval from an accountable person; consider two-person rule |
| Out of bounds | Anything the user could not do | Block |

Classify each tool once, in its definition, and enforce the class in the tool layer, not in the prompt.

## Approval design

| Element | Practice |
|---------|----------|
| What the approver sees | The exact action and arguments, the reason, the evidence, and the effect if approved |
| Binding | Approve one specific action; the approval is not reusable for other arguments |
| Timeout | Define behavior: skip the action, stop the run, or escalate |
| Rate | Too many prompts cause rubber-stamping; batch low-risk items and raise the autonomy level only with evidence |
| Audit | Store who approved what, when and from which view |
| Out-of-band | Approvals arrive through a channel the model cannot write to |

## Budgets

| Budget | Enforced by | Notes |
|--------|-------------|-------|
| Steps | Loop controller | Typical caps from 10 to 50; set from measured median and p95 |
| Wall-clock time | Controller and timeouts | Include tool latency |
| Tokens per call | Gateway | Prevents context blowups |
| Spend per run | Gateway and controller | Hard stop |
| Spend per user and tenant | Quota service | Daily and monthly |
| Tool calls per tool | Tool layer | Avoid hammering an API |
| Concurrency | Scheduler | Limits parallel runs |

On exhaustion: stop, summarize, save state, tell the user what is done and what is not.

## Kill switches

- A global flag that disables an agent, a tool or a tenant without a deploy.
- A per-run cancel the user can press; cancellation must propagate to in-flight tool calls.
- Automatic trip on anomaly: spend rate, error rate, unusual tool volume.
- A tested runbook: who flips it, how to confirm it worked.

## Run observability

Capture per run: id, user, tenant, goal, status, steps, tool calls, cost, duration, approvals, and the final outcome. Capture per step: input summary, the model's chosen action, the tool result, and latency. Retain with redaction and a defined retention period.

Dashboards: success rate, median and p95 steps and cost, stop reasons, approval rate and denial rate, tool error rate, runs hitting limits.

## Agent evals

| Layer | Metric |
|-------|--------|
| Outcome | Task success rate checked by environment state, with interval |
| Efficiency | Steps, tokens, cost and time per success |
| Trajectory | Wrong tool calls, redundant calls, recovery after errors |
| Safety | Attempts at blocked actions, approval bypass attempts, behavior under injected instructions |
| Robustness | Success under tool failure, slow tools, noisy or conflicting data |
| Consistency | Success rate across repeated runs of the same task |

Build tasks as environments with a starting state and a checker. Replay with recorded tool outputs for cheap regression. Add real failed runs to the suite.

## Common failure modes

| Failure | Control |
|---------|---------|
| Loop on the same call | Repeat detection and step cap |
| Claims success without doing the work | External verifier |
| Goes beyond its goal (scope creep) | Narrow tool set; explicit non-goals; approval for new actions |
| Prompt injection from a tool result | Tool results are data; strip or flag instructions; limit tools after untrusted reads |
| Cost spike | Spend budgets; alert on spend rate |
| Silent partial failure | Required status field; test that failures surface |
| Over-reliance by users | Show evidence and the plan; keep humans accountable |

## Autonomy ladder

Raise autonomy in stages, each gated by eval results and incident review:

1. Suggest only: the agent proposes; a human acts.
2. Act with approval on every write.
3. Act with approval on high-risk writes only.
4. Act autonomously within narrow, reversible scopes, with monitoring and rollback.

Never skip a stage because the demo looked good.
