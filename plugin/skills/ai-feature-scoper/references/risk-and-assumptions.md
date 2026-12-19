# Risk and Assumptions

Risk tier decides how much evidence, review and control a feature needs. The assumption ledger keeps the brief honest about what is known.

## Risk tiers

Assign the highest tier that applies. Tiers are an engineering aid, not a legal classification; check legal duties with counsel.

| Tier | Description | Examples | Minimum controls |
|------|-------------|----------|------------------|
| 1 Low | Internal, reversible, human reads before use | Draft emails, internal search | Basic evals, logging, feedback button |
| 2 Medium | Customer-facing or semi-automated, errors are recoverable | Support answers, summaries shown to users | Eval suite with slices, guardrails, monitoring, rollback |
| 3 High | Affects money, access, health, safety, employment, legal rights, or minors | Credit decisions, triage, hiring filters | Human decision, audit trail, bias evals, red team, sign-off |
| 4 Restricted | Prohibited or needing legal review before any build | Social scoring, covert manipulation, certain biometric uses | Stop; escalate to legal and compliance |

Triggers that raise the tier: automated decisions about people, personal or sensitive data, actions with external effect (payments, emails, deletes), regulated domains, and users who cannot easily verify the output.

## Harm scan

For each of these ask who is hurt, how badly, how likely, and how fast it is noticed:

1. Wrong answer acted on
2. Harmful or inappropriate content
3. Private data exposed or retained
4. Unauthorized action taken by a tool
5. Unfair outcomes across groups
6. Over-reliance by users on a confident wrong answer
7. Cost or availability harm from abuse

Write one line per hit with a control. A harm with no control is an open risk the owner must accept in writing.

## Assumption ledger

| ID | Assumption | Type | Check | Owner | Due | Status |
|----|-----------|------|-------|-------|-----|--------|
| A1 | 80% of tickets are in English | Data | Count language in 500 recent tickets | PM | Day 1 | unverified |
| A2 | The model can extract the 12 fields from scans | Capability | Spike on 40 documents | Eng | Day 2 | unverified |
| A3 | Users read citations | Behavior | Click-through in pilot | PM | Pilot | unverified |
| A4 | Source data is accessible via API | Access | Call the API with a service account | Eng | Day 1 | verified |

Types: data, capability, behavior, access, cost, legal, operations.
Status: unverified, verified (with evidence link), contradicted (with the change it forces).

Rules:

- Every assumption that would change the design if false needs a check and a date.
- Capability assumptions are checked by running the model on real examples, never by reasoning.
- Re-read the ledger at each phase gate; contradicted assumptions reopen the brief.

## Spike plan

| Field | Content |
|-------|---------|
| Question | The one assumption the spike tests (usually capability) |
| Data | 30 to 50 real examples with labels; include hard and refusal cases |
| Procedure | Simplest rung that could work; fixed prompt; temperature set for repeatability |
| Pass line | Written before running, tied to the pilot threshold |
| Time box | One to three days |
| Output | Results table, failure clusters, cost and latency per request, recommendation |

Spike results are directional: with 40 examples the interval is wide. Use them to rule ideas out, not to promise a launch number.

## Go, no-go, rescope

| Decision | When |
|----------|------|
| Go | Spike passes the pilot line, risks have controls, budgets look reachable |
| Rescope | Spike passes on a narrower input class, or only with human review |
| No-go | Spike misses the line and failures are capability-limited, or the baseline already meets the need |

A no-go with a clear reason is a good outcome; it saved the build cost.

## Handoff to design

Send design the brief, the ten examples, the ledger with open items, the tier and required controls, and the spike results. Design must not silently drop a control the tier requires.

## Example ledger rows

| Id | Assumption | Status | Evidence or next check |
|----|------------|--------|------------------------|
| A-001 | At least 500 labeled tickets per language are available | unverified | Ask support ops for an export; count by language |
| A-002 | Agents accept a suggested reply without editing in 40% of cases | unverified | Pilot with 20 agents for two weeks |
| A-003 | Customer text may be sent to the provider | verified | Legal sign-off, ticket LEG-212 |
| A-004 | Users type in English | contradicted | 31% of last month's tickets are in Hindi or Gujarati |

A contradicted row must change the brief. Do not leave it in the ledger and carry on.
