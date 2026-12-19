# Design: <feature or change name>

Change id: <C-001>
Brief: <path>
Owner: <name>
Status: draft | approved

## 1. Pattern choice

Rung on the pattern ladder: <0 to 7>. Why the lower rungs do not meet the target (with measured results where they exist): <text>.

## 2. Architecture

Diagram or numbered flow. Mark: where untrusted text enters, where permission filters apply, where side effects happen, and where humans approve.

## 3. Components

| Component | Choice | Alternatives considered | Reason |
|-----------|--------|-------------------------|--------|

## 4. Failure modes

| Failure | Likelihood | Impact | Handling | Test |
|---------|------------|--------|----------|------|

## 5. Budgets

Latency p95 <s>. Cost per request <usd>. Steps <n>. Tokens in context <n>. How each was derived.

## 6. Security and privacy

Threats considered (ids from the threat model), controls, data map entries.

## 7. Evaluation plan

Link to the eval plan: `<path>`. Primary metric, guardrails, thresholds set before building.

## 8. Rollout and rollback

Change class: <C0 to C4>. Stages and exit criteria. Rollback triggers and steps.

## 9. Decisions (ADR entries)

| Id | Decision | Status | Date | Cites |
|----|----------|--------|------|-------|
| D-001 | <decision in one sentence> | accepted | <date> | A-004, run:<id> |

For each decision: context, options, choice, consequences, and what evidence would make us revisit.
