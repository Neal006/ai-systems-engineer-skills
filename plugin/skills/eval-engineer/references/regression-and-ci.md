# Regression and CI

An eval that does not run on every change protects nothing. Put evals in the workflow where decisions happen.

## Eval tiers

| Tier | When | Size | Time | Gate |
|------|------|------|------|------|
| Unit and schema | Every commit | Hundreds of code checks, no model | Seconds | Hard |
| Smoke | Every pull request | 20 to 50 key cases | Minutes | Hard on regressions |
| Standard | Nightly and on merge to main | Full dev and regression sets | Under an hour | Hard on guardrails, soft on primary |
| Release | Before shipping | Full held-out, safety, load | Hours | Hard, with review |
| Online | After release | Sampled live traffic | Continuous | Alerts and rollback triggers |

## What blocks a merge

Define in advance:

1. **Guardrail metrics** must not drop by more than the allowed margin (for example safety pass rate, schema validity, abstention correctness).
2. **Primary metric** must not regress beyond the noise margin; improvement claims need the paired interval to exclude zero.
3. **Regression suite** (past failures) must pass fully, or each failure must be explained and approved.
4. **Cost and latency** stay inside budgets.

Write the rule in a file in the repo, not in someone's head.

```yaml
# evals/gates.yaml
primary:
  metric: answer_correct
  rule: "candidate - baseline lower bound >= -0.02"   # no meaningful regression
guardrails:
  - {metric: schema_valid, min: 0.99}
  - {metric: injection_blocked, min: 0.98}
  - {metric: abstain_when_no_source, min: 0.90}
regression_suite: {must_pass: all}
budgets: {p95_latency_s: 6.0, cost_per_task_usd: 0.04}
```

## Comparing candidate to baseline

- Run both on the same cases; compute per-case differences.
- Use a paired bootstrap for the interval:

```bash
python3 "${CLAUDE_PLUGIN_ROOT}/runtime/aisecheck.py" compare baseline.jsonl candidate.jsonl --metric score
```

- Verdict: improved (lower bound above zero), regressed (upper bound below zero) or inconclusive.
- For nondeterministic systems, run several seeds and include run-to-run variance.

## Flaky evals

| Cause | Fix |
|-------|-----|
| Sampling noise | Temperature 0 where possible; repeat and average; larger sets |
| Judge variance | Pin judge; temperature 0; majority of 3 for borderline cases |
| External dependencies | Mock or record tool and web results |
| Rate limits and timeouts | Retries with backoff; separate infrastructure failures from model failures |
| Order effects | Shuffle and fix the seed |

Track flake rate: rerun a sample of failures. If more than a few percent flip, fix the eval before trusting gates. Mark infrastructure errors as "error", not "fail".

## Cost control

- Cache model calls keyed by (model, prompt hash, settings, input) for deterministic reruns.
- Run cheap checks first; skip judge calls on cases already failing code checks.
- Sample for smoke tests; stratify by slice.
- Set a maximum spend per run and fail clearly when exceeded.
- Report eval cost next to the results.

## Storing results

Each run stores: commit, dataset version, grader versions, model and prompt versions, settings, seeds, per-case outputs and scores, aggregate metrics with intervals, cost, and time. Keep outputs so a failure can be inspected without rerunning.

```json
{"run_id": "2026-12-19T10-02", "commit": "a1b2c3d", "dataset": "support-qa@v7",
 "system": {"model": "provider/model-2026-10-01", "prompt": "answer@v14"},
 "judge": {"model": "provider/judge-2026-09-01", "rubric": "faith@v3", "kappa": 0.71},
 "metrics": {"answer_correct": {"value": 0.84, "ci": [0.80, 0.88], "n": 400}}}
```

## Dashboards and reviews

- Trend of primary and guardrail metrics by commit, with intervals.
- Slice table, sorted by worst performance.
- Top failing cases and new failures since the last run.
- Weekly review: read 20 random outputs and 20 failures by eye. Metrics miss things people notice.

## Maintenance

| Task | Cadence |
|------|---------|
| Add production failures to the regression suite | Weekly |
| Refresh the dev set from recent traffic | Monthly |
| Re-calibrate judges | On judge change and quarterly |
| Retire stale or wrong cases | Quarterly |
| Check for leakage into prompts and training data | On each dataset or prompt change |
| Re-measure baselines when the task or model changes | On change |

When a case's gold label is wrong, fix the label and record the change; do not delete failing cases to make numbers look good.

## Release checklist

- [ ] Held-out result with interval and slices attached
- [ ] Guardrails pass; regression suite passes
- [ ] Cost and latency within budget
- [ ] Safety and injection suite results attached
- [ ] Rollback plan and online monitors ready
- [ ] Known gaps written in the system card
