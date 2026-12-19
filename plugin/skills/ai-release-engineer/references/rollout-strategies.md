# Rollout Strategies

Offline evals tell you whether a change is likely good. Staged rollout tells you whether it is good on real traffic, with a limit on the damage if it is not.

## Stages

| Stage | Traffic | Users see it? | Purpose | Exit criteria |
|-------|---------|---------------|---------|---------------|
| Offline eval | Dataset | No | Quality, safety, cost on known cases | Gates pass |
| Shadow | Copy of live requests | No | Compare outputs and cost on real inputs; find crashes | No errors, quality proxy within bounds, cost within budget |
| Internal | Staff only | Yes | Catch obvious problems | No blockers after fixed period |
| Canary | 1 to 5% | Yes | Measure real impact | Metrics inside bounds for the planned period and sample size |
| Ramp | 10, 25, 50% | Yes | Scale check | Same, plus capacity ok |
| Full | 100% | Yes | Release | Keep old version warm during rollback window |

Skip stages only for low-class changes (see the change classes in `SKILL.md`).

## Shadow mode

Send each request to both versions; return only the current version's answer. Compare:

- Error and timeout rates, latency and cost
- Output differences, scored by code checks and a calibrated judge
- Safety and policy flags
- Disagreement cases for human review

Shadow cannot measure user reaction. It also doubles cost for the shadowed share; sample if needed. Do not let the shadow path trigger real side effects: disable write tools or point them at stubs.

## Canary

Choose the cohort carefully: random users (for unbiased estimates), or low-risk segments first. Keep the same users on the same version (sticky assignment) so conversations stay consistent.

Monitor against bounds set before launch:

| Metric | Type | Example trigger |
|--------|------|-----------------|
| Error rate, timeouts | Hard | Above 2 times baseline for 5 minutes: auto rollback |
| Safety violations or policy flags | Hard | Any critical event: auto rollback; page owner |
| Cost per request | Hard | More than 30% above budget: rollback or pause |
| p95 latency | Soft | 25% above baseline for 30 minutes: pause and review |
| Quality proxy (judge score, thumbs, escalation, edit rate) | Soft | Lower bound of the interval drops below the baseline minus the margin |
| Task completion | Soft | Same |

Hard triggers act automatically; soft triggers pause the ramp and ask a human.

## A/B tests

Use when the question is "which is better for users" and offline metrics cannot answer it.

| Item | Guidance |
|------|----------|
| Hypothesis | One primary metric, written before the test |
| Sample size | Compute from the baseline rate and the minimum effect worth detecting |
| Randomization | By user, sticky; check balance of key traits |
| Duration | Cover weekly cycles; set the end before starting |
| Stopping | Fixed horizon, or a sequential method designed for early stopping; do not peek and stop on the first good-looking result |
| Guardrails | Safety, cost, latency tracked as hard limits |
| Analysis | Interval on the difference; check segments; check novelty effects |
| Interference | AI features can change user behavior and spill over to others; consider cluster randomization when needed |

Use the script for planning: `python3 "${CLAUDE_PLUGIN_ROOT}/runtime/aisecheck.py" sample-size --baseline 0.80 --delta 0.03`.

## Feature flags

- Put each new behavior behind a flag with a default off.
- Flags allow targeting (cohort, tenant, region) and instant disable without a deploy.
- Record the flag state in request logs.
- Remove flags after the rollout is complete; stale flags make behavior hard to reason about.
- Protect flag changes with the same review as code, and log who changed them.

## Rollback

| Trigger kind | Action |
|--------------|--------|
| Hard metric breach | Automatic: flip flag or alias to the previous version |
| Soft metric breach | Pause ramp; owner decides within a set time |
| Incident (leak, harmful output) | Disable feature or tool; follow the incident process |
| Provider outage or deprecation | Switch to the fallback model through the gateway |

Rollback readiness:

- The previous version is deployed or one command away.
- Index and prompt versions are switchable by alias or flag.
- Data migrations are backward compatible, or the schema change is reversible.
- Rollback was tested in staging within the last quarter.
- The runbook names who can roll back, and how to confirm it worked.

Note that rolling back a model does not undo side effects that an agent already caused; plan compensation steps for write tools.

## Model upgrades and deprecations

1. Create the candidate config with the new dated model id.
2. Run the standard eval and the safety suite; compare paired with the current model.
3. Fix prompts for the new model if needed, then re-eval (new models respond differently to the same prompt).
4. Shadow, canary, ramp as for any C2 change.
5. Keep the old model as fallback until its end date, then remove it.

## Release note template

```markdown
# Release rel-2026-12-18.2
Class: C2
Changes: prompt support_answer 13 -> 14; model unchanged; index docs-2026-12-18-embv3
Evidence: eval run <id>; answer_correct 0.84 [0.80, 0.88] vs 0.81 [0.77, 0.85]; guardrails pass
Risks: longer answers (+9% tokens); slice "billing" n=42, indicative only
Rollout: shadow 2 days, canary 5% for 3 days, ramp to 100% over a week
Rollback: flag support_answer_v14 off; owner on-call-ai
```
