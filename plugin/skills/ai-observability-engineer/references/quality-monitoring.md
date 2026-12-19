# Quality Monitoring

Offline evals measure the past. Production monitoring tells you whether quality holds on today's traffic, with today's users, documents and model behavior.

## Layers of online quality signal

| Layer | Coverage | Cost | Example |
|-------|----------|------|---------|
| Code checks on every request | 100% | Near zero | Valid JSON, citation ids exist, length bounds, language match, no banned content |
| Behavioral proxies | 100% | Zero | Abstain rate, regenerate rate, edit distance on drafts, escalation to human, tool error rate |
| Judge scoring on a sample | 1 to 10% | Medium | Faithfulness, helpfulness, policy compliance |
| User feedback | Sparse | Zero | Thumbs, comments, reports |
| Human review of a sample | 20 to 100 per week | High | Gold-standard quality estimate |

Combine layers. Calibrate judges and proxies against human review, and re-check that relationship regularly.

## Metrics and definitions

Write each metric's definition once:

| Metric | Definition | Slice by |
|--------|------------|----------|
| Valid response rate | Passes schema and citation checks / all responses | Feature, release |
| Faithfulness (sampled) | Mean judge score on sampled RAG answers | Source type, tenant |
| Abstain rate | Abstained / all; plus abstain-correct on a labeled sample | Topic |
| Regenerate rate | Regenerations / answers shown | Feature |
| Escalation rate | Handed to human / conversations | Topic |
| Task completion | Runs reaching verified done / runs | Agent task type |
| Guardrail trip rate | Blocked or modified / all | Rule |
| Cost per successful task | Total cost / successful tasks | Feature |

Always show counts with intervals. Small slices need wider intervals; mark them.

## Drift

Drift means the world changed under the system. Common kinds:

| Kind | Example | Detection |
|------|---------|-----------|
| Input drift | New topics, languages or lengths | Compare input feature distributions with a reference window: PSI, KS test on length; cluster embeddings and watch cluster shares |
| Data drift (knowledge) | Documents change; index goes stale | Index age, ingestion lag, retrieval score distribution |
| Output drift | Answers get longer, more refusals | Track length, refusal rate, style features |
| Model drift | Provider updates model behind an alias | Pinned dated ids; daily canary eval; alert on score change |
| Label or policy drift | Business rules change | Review rubric and gold set on policy changes |
| Tool drift | An API changes its output | Contract tests, tool error rates |

A simple PSI for a binned feature:

```python
import math

def psi(ref: list[float], cur: list[float], eps: float = 1e-6) -> float:
    """Population stability index over matching bin proportions."""
    return sum((c - r) * math.log((c + eps) / (r + eps)) for r, c in zip(ref, cur))
# Rule of thumb (a convention, not a law): < 0.1 small, 0.1-0.25 moderate, > 0.25 large shift
```

Drift is a prompt to look, not proof of harm. Check whether quality metrics moved too.

## Canary evals in production

Run a small fixed eval set (20 to 100 cases) against the live configuration on a schedule (for example daily). It detects provider-side model changes, broken tools and index problems before users report them. Alert when the score falls outside its normal band.

## Dashboards

| Dashboard | Panels |
|-----------|--------|
| Health | Request rate, error rate, latency percentiles, fallback rate, queue depth |
| Quality | Valid response rate, sampled judge scores with intervals, abstain and escalation rates, feedback rate, by feature and slice |
| Cost | Spend per day, cost per request, by model and feature, cache hit rate, budget burn |
| Safety | Guardrail trips by rule, injection flags, PII detections, blocked tool calls |
| Agents | Success rate, steps, stop reasons, approvals, tool errors |
| Release | Versions in production, canary comparison, change markers |

Add release markers to every chart so changes line up with effects.

## Alerts

Alert on symptoms first; keep cause-level signals for dashboards.

| Alert | Example threshold | Severity | Runbook action |
|-------|-------------------|----------|----------------|
| Error rate | Above 3 times baseline for 5 minutes | High | Check provider status, fail over |
| p95 latency | Above 1.5 times baseline for 15 minutes | Medium | Check queues, provider, retrieval |
| Cost spike | Spend rate above 2 times normal for 1 hour | High | Find the tenant or loop; apply limits |
| Quality drop | Judge score lower bound below baseline minus margin for 2 days | Medium | Compare versions; check drift |
| Guardrail trips | Critical category any occurrence | High | Review traces; consider disabling feature |
| Canary eval | Score outside band | Medium | Check provider changes, index, tools |
| Index freshness | Lag above target | Medium | Check ingestion jobs |

Set thresholds from observed baselines, review them monthly, and delete alerts nobody acts on. Each alert has an owner and a runbook.

## Sampling for review

- Random sample per slice, so every slice gets coverage.
- Add all flagged items: low judge score, negative feedback, guardrail trips, long agent runs, loop stops.
- Add some "high-confidence" outputs to catch confident errors.
- Rotate reviewers; use a rubric; measure reviewer agreement.
- Report the human-estimated quality with an interval each week.

## Judge risks in production

- The judge sees real user data: apply the same privacy rules as for traces.
- Judge cost scales with sample rate; keep it bounded.
- Judge drift: pin the judge and check it against human labels monthly.
