# Cost and Latency

Cost and latency are product requirements. Budget them like quality, measure them per request, and review them at each change.

## Token economics

```
cost = input_tokens * input_price + cached_input_tokens * cached_price + output_tokens * output_price
```

Read current prices from the provider's pricing page; they change and differ by model, cached versus uncached input, and batch versus real-time use. Output tokens usually cost more than input tokens and also set latency.

| Lever | Effect | Check |
|-------|--------|-------|
| Shorter prompts | Cuts input cost and time | Eval after cuts |
| Prompt caching | Cheaper repeated prefix | Hit rate |
| Smaller model for easy steps | Large savings | Quality per route |
| Output length caps | Cuts the costlier tokens | Truncation rate |
| Concise tool results | Fewer input tokens per agent step | Eval of task success |
| Batch API for offline work | Lower price at higher latency | Deadline fits |
| Fewer retries and repairs | Avoids repeated spend | Repair rate |
| Retrieval top-k tuning | Fewer context tokens | Recall at k |

## Budget table

| Level | Example | Enforcement |
|-------|---------|-------------|
| Request | $0.05 and 6,000 input tokens max | Gateway rejects or truncates |
| Session or run | $1.00 for an agent run | Orchestrator stops and reports |
| User per day | $2.00 | Quota service |
| Tenant per month | Contracted cap | Alerts at 50, 80, 100% |
| Feature per month | Finance-approved | Dashboard and alert |
| Global | Hard kill threshold | Kill switch |

Enforce in code; a dashboard alone does not stop a runaway loop.

## Unit economics

Compute cost per **successful outcome**, not per call:

```
cost_per_success = total_cost / successful_tasks
```

Include retries, repairs, escalations to a stronger model, retrieval and embedding cost, human review time, and infrastructure. A cheaper model with a lower success rate and more review can cost more.

## Latency budget

Split the end-to-end target across steps:

| Step | Budget (example) |
|------|------------------|
| Auth and routing | 30 ms |
| Retrieval and rerank | 250 ms |
| Prompt assembly | 20 ms |
| Model time to first token | 700 ms |
| Generation (streamed) | up to 4 s |
| Validation and post-processing | 50 ms |

| Metric | Why |
|--------|-----|
| Time to first token (TTFT) | Perceived speed for streaming UIs |
| Inter-token latency or tokens per second | Reading speed; total length |
| End-to-end p50, p95, p99 | Tail experience |
| Queue time | Capacity problems show here first |

## Latency levers

| Lever | Notes |
|-------|-------|
| Stream output | Biggest perceived gain for chat |
| Reduce output length | Linear effect on generation time |
| Run independent steps in parallel | Retrieval and tool calls that do not depend on each other |
| Smaller or faster model on the critical path | Check quality |
| Prompt caching | Lowers time to first token on long prefixes |
| Speculative or pre-computed work | Prefetch likely context |
| Region and connection reuse | Place the gateway near the provider region; reuse connections |
| Remove sequential LLM hops | Merge steps when an eval shows no loss |

## Load testing

1. Record a realistic mix of prompts from traces, with real token-length distributions.
2. Ramp concurrency; record p50, p95, p99, error rate and 429 rate per model.
3. Test with and without cache hits.
4. Find the concurrency where p95 breaks the budget; set limits below it.
5. Repeat after prompt, model or provider changes.

Use synthetic traffic against a staging account with spend caps; never load test production keys without approval.

## Cost control checklist

- [ ] Per-call max output tokens and timeouts set
- [ ] Per-request, user, tenant and feature budgets enforced in code
- [ ] Step limit and spend limit on every agent run
- [ ] Alerts on spend rate (dollars per hour) and on cost per success
- [ ] Batch API used for non-interactive work where it fits
- [ ] Cache hit rate tracked
- [ ] Monthly forecast with a 10x scenario
- [ ] Owner named for the provider invoice

## Forecast template

```
requests/month × (input_tokens × price_in + output_tokens × price_out)
+ embedding and rerank calls
+ retries and repairs (multiply by 1 + repair_rate)
+ human review (items × minutes × rate)
= monthly estimate; repeat at 3x and 10x volume
```

Write each assumption next to its number so reviewers can challenge it.

## Anti-patterns

- Measuring cost per call, not per outcome
- Optimizing tokens before measuring where they go
- Switching to a cheaper model with no eval
- No spend cap on background or agent jobs
- Hiding cost in a shared account with no tags
