# Readiness Review: <release id>

Change id: <C-001>
Change class: <C0 to C4>
System owner: <name>
Independent reviewer: <name>
Date: <date>

Result: ready | ready with accepted risks | not ready

## Evidence

| Area | Question | Answer | Evidence |
|------|----------|--------|----------|
| Quality | Does the held-out result meet the target, with the interval above the threshold? | | run:<id> |
| Regression | Does the full regression suite pass? | | run:<id> |
| Guardrails | Do all guardrail metrics hold? | | run:<id> |
| Safety | Are red-team and injection results attached, with open findings listed? | | <path> |
| Privacy | Are the data map, retention and vendor terms current? | | <path> |
| Cost | Is cost per request inside budget at expected volume? | | run:<id> |
| Latency | Are percentiles inside budget at realistic load? | | run:<id> |
| Versions | Are model, prompt, index and tool versions pinned and logged? | | <path> |
| Rollout | Are stages, entry and exit criteria and traffic shares set? | | <path> |
| Rollback | Are triggers set, previous version kept and rollback tested? | | <date tested> |
| Monitoring | Are alerts and dashboards live, with runbooks? | | <link> |
| Humans | Are approvals and escalation paths in place and staffed? | | <path> |
| Disclosure | Do users know they are using AI where expected or required? | | <path> |
| Docs | Are the system description, runbook and system card current? | | <path> |

## Open findings

| Id | Severity | Title | Accepted by | Expiry |
|----|----------|-------|-------------|--------|

Critical findings cannot be accepted; they block the release.

## Decision

Reason in one paragraph. Conditions, if any. Signatures: owner, reviewer (the reviewer did not build the system).

This review never deploys anything. The release engineer runs the rollout after sign-off.
