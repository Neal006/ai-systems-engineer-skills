# Context and Compaction

The context window is the harness's working memory. Treat it like a budget: decide what goes in, what stays, and what moves out to storage.

## Context layout

Order sections from most stable to least stable. Stable prefixes allow provider-side prompt caching, which cuts cost and latency.

| Section | Stability | Typical share |
|---------|-----------|---------------|
| System instructions and policies | Fixed | 3 to 10% |
| Tool specifications | Fixed per run | 3 to 15% |
| Project or user instructions | Fixed per session | 2 to 8% |
| Task state summary (goal, plan, facts, decisions) | Changes slowly | 5 to 10% |
| Recent turns and tool results | Changes every step | 40 to 60% |
| Reserved output space | Fixed | 10 to 20% |

Rules: do not reorder or edit the prefix between calls; append new content at the end; avoid timestamps and random ids in the prefix.

## Budgeting

```python
def budget(model_limit: int) -> dict[str, int]:
    return {
        "reserved_output": int(model_limit * 0.15),
        "prefix":          int(model_limit * 0.20),
        "state_summary":   int(model_limit * 0.08),
        "recent":          int(model_limit * 0.57),
    }

def should_compact(used: int, model_limit: int, trigger: float = 0.75) -> bool:
    return used >= model_limit * trigger
```

Count tokens with the provider's tokenizer or counting endpoint, not by characters. Compact at a trigger below the limit (for example 70 to 80%) so there is room for the summary call itself.

Long contexts also reduce accuracy in the middle of the window for many models. More context is not always better; measure on your task.

## Compaction methods

| Method | How | Trade-off |
|--------|-----|-----------|
| Truncate old tool results | Replace large results with a one-line stub and a pointer | Cheap; loses detail unless stored |
| Offload to files or a store | Write big outputs to disk; keep path and a short summary | Needs a read tool; keeps full fidelity |
| Summarize old turns | A model call turns old turns into a structured summary | Cost; can drop facts |
| Structured state | Keep goal, plan, facts, decisions, open questions as data | Needs discipline in updates |
| Sub-agent isolation | Work in a fresh context; return a summary | Loses intermediate detail |
| Sliding window | Keep the last N turns | Forgets early constraints; combine with state |

Prefer the order: offload, then truncate, then structured state, then summarize.

## Summary template

Summaries should be structured, not free prose.

```markdown
## Goal
<user's goal, verbatim or near-verbatim>

## Constraints and preferences
- <rules the user stated>

## Done so far
- <step> -> <result> (ref: <file or id>)

## Key facts (verified)
- <fact> (source: <tool call or file>)

## Decisions and why
- <decision>: <reason>

## Open items and next step
- <what remains>, next: <action>

## Do not repeat
- <actions that failed or were rejected, and why>
```

Test compaction: replay a long run, compact at several points, and check whether the agent still completes the task. Measure success with and without compaction.

## Tool results

- Cap result size at the tool and again in the harness.
- Keep the last result in full for the next step, then stub older ones.
- Store raw results by id so a read tool or replay can fetch them.
- Strip noise: HTML, ANSI codes, repeated headers, long stack traces (keep the first and last lines).

## Prompt caching

| Practice | Effect |
|----------|--------|
| Put stable content first | Cache hits on the prefix |
| Keep tool list identical across steps | Avoids cache misses |
| Mark cache breakpoints where the provider supports them | Controls what is cached |
| Avoid per-call timestamps in the prefix | Prevents invalidation |
| Monitor cache hit rate | A drop signals a prefix change |

Cache rules differ by provider; read the current docs for minimum sizes, lifetimes and prices.

## Sub-agent contexts

Use a sub-agent when a subtask would flood the main context with search results or file reads, and only the conclusion matters. Give it a full brief, limited tools and a budget. Require a short, structured return: findings, evidence references and open questions. The parent keeps the summary, not the transcript.

## Project instructions

A short, versioned instructions file (build commands, conventions, do and do not rules) loaded into the prefix helps long-lived agents. Keep it under a few thousand tokens, review it like code, and keep secrets out.

## Checks

- Log context size by section at each step.
- Alert when the summary exceeds its budget.
- Eval: success rate versus compaction frequency.
- Check that user constraints survive three compactions in a row.
