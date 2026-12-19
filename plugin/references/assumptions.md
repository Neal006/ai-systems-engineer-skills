# Assumption Ledger

Every AI project rests on assumptions about users, data, models and costs. Most failures come from assumptions that were never written down. Keep one ledger per system, in `ai/assumptions.md` in the repository.

## Entry fields

| Field | Content |
|-------|---------|
| Id | A-001, A-002, and so on |
| Statement | One testable sentence |
| Why we believe it | Source: data, user research, vendor docs, a past eval |
| If wrong | What breaks, and how badly |
| How to test | The cheapest check that would show it is wrong |
| Status | Open, confirmed, refuted, retired |
| Owner and date | Who checks it, and by when |

## Example

```markdown
| Id | Statement | Why | If wrong | Test | Status |
|----|-----------|-----|----------|------|--------|
| A-004 | 90% of tickets are in English | Support export, Oct 2026 | Retrieval and eval miss the other 10% | Language ID on 2,000 tickets | Open |
| A-007 | Provider model keeps format on long inputs | Vendor docs | Schema failures above 6k tokens | Eval slice: input length > 6k | Confirmed 2026-12-02 |
```

## Rules

1. Write assumptions when you notice them, in the moment. Do not wait for a review.
2. Test the assumptions with the highest "if wrong" impact first.
3. A refuted assumption triggers a review of every decision that cited it. Link decisions (ADRs) to assumption ids.
4. Do not delete refuted entries; mark them refuted with the date and the evidence.
5. When an assumption was only believed because a demo worked, say so in "Why we believe it". It is weak evidence.
6. In `build:execute`, when the code or data shows that a spec assumption is wrong, record it here instead of silently working around it, and tell the owner.

## Categories to check

| Category | Prompts |
|----------|---------|
| Users | Who uses it, how often, in which language and context? |
| Inputs | Length, format, noise, rate of bad input |
| Data | Freshness, permissions, quality, volume |
| Model | Capability on this task, stability across versions, rate limits |
| Quality | What accuracy is needed; what an error costs |
| Cost | Tokens per request, requests per user, price changes |
| Latency | User tolerance; model and tool times |
| Safety | Misuse likelihood; sensitive topics |
| Operations | Who is on call; how fast can we roll back |
| Legal | Data rights, vendor terms, disclosure duties |
