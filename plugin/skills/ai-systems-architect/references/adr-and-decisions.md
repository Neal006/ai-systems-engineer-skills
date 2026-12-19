# ADRs and Decisions

An architecture decision record (ADR) captures one decision, why it was made, and what was rejected. In AI systems most ADRs are about reversible, measurable choices, so each should name the metric that would reverse it.

## ADR template

```markdown
# ADR-NNN: <decision in one line>

Status: proposed | accepted | superseded by ADR-MMM
Date: YYYY-MM-DD
Deciders: <names or roles>

## Context
The problem, constraints, and the brief's metrics and budgets this touches.

## Decision
What we will do, in one paragraph.

## Evidence
Eval runs, spikes or benchmarks, with dataset, sample size, metric, confidence interval
and config. "Not measured" is a valid entry; say so and name the follow-up.

## Alternatives considered
| Option | Why not |
|--------|---------|

## Consequences
Cost, latency, failure modes and operational load added. Security and privacy impact.

## Reversal trigger
The measurable condition that reopens this decision, and the rollback path.
```

## Decisions that always get an ADR

- Pattern rung chosen and rungs rejected (see the pattern ladder)
- Model and provider selection, including the fallback chain
- Retrieval design: chunking, embedding model, index, reranker
- Agent control flow, tool set and permission model
- Where prompts, models and indexes are versioned and who approves a change
- Data retention for prompts, outputs, traces and feedback
- Human-in-the-loop points and the approval policy
- Build versus buy for any component on the critical path

## Build versus buy

| Question | Lean buy | Lean build |
|----------|----------|------------|
| Is it a differentiator? | No | Yes |
| Does a mature option meet the SLO and compliance needs? | Yes | No |
| Can the team operate it at 3 a.m.? | Managed service | Team has the skills and on-call |
| Is data movement restricted? | Vendor supports your region and terms | Must stay in your boundary |
| Exit cost if the vendor fails or reprices | Low, thin interface | High; wrap behind your own interface or build |
| Total cost at 10x volume | Vendor pricing still fine | Unit economics break |

Always compare at expected volume and at 10x, including people time.

## Model and provider selection

| Criterion | How to decide |
|-----------|---------------|
| Quality | Your eval set, not public leaderboards |
| Latency | p50 and p95 under your prompts and concurrency |
| Cost | Per request at your token mix, with caching and batch discounts |
| Context and modality | Longest input, images, audio, tool support |
| Reliability | Rate limits, regional availability, error history |
| Terms | Data retention, training on your data, residency, certifications |
| Lifecycle | Deprecation policy, snapshot pinning, migration effort |

Run at least two candidates on the same eval set. Keep the loser as the fallback if it is close.

## Lock-in control

- One internal interface for completion, embedding and rerank calls.
- Prompts stored as files with provider-neutral variables; keep provider-specific tuning in a small adapter.
- Store raw inputs and outputs (with retention rules) so a new provider can be evaluated on real traffic.
- Re-run the full eval on a second provider every quarter; keep the result in the repo.

## Reviewing a design

Checklist before accepting:

1. Does the design name its metric, budget and risk tier from the brief?
2. Is each rung choice backed by evidence or marked "not measured"?
3. Are trust boundaries drawn, and is all external text treated as untrusted?
4. Does each call have timeout, limit, retry, fallback and owner?
5. Are eval, rollout, rollback and monitoring plans present and testable?
6. Are the cost numbers computed from stated assumptions?
7. Is there a reversal trigger on each ADR?

## Keeping ADRs alive

- Store in the repo under `docs/adr/`, one file per decision, numbered.
- Link ADRs from the system description and from the code that implements them.
- Supersede, never edit history: a changed decision gets a new ADR that links to the old one.
- Review open ADRs when a model, provider or price changes.
