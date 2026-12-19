# Baselines and Metrics

A metric without a baseline and a sample size is a guess. Define all three before design.

## Baselines

| Baseline | Use when | How to measure |
|----------|----------|----------------|
| Human process today | Replacing or assisting people | Sample 100 recent cases; time and error rate |
| Rules or keyword search | Structured or repetitive text | Write the 20-line version; run on the eval set |
| Majority class or random | Classification | One line of code; shows how hard the task really is |
| Existing model or vendor tool | Upgrading a system | Run it on the same eval set |
| Previous version of this system | Improving a system | Frozen snapshot of prompt, model and index |

Report every candidate against the best baseline, not the weakest.

## Metric families

| Task | Primary candidates | Notes |
|------|--------------------|-------|
| Classification, routing | Precision, recall, F1 per class | Report per class; macro-average hides rare classes |
| Extraction | Field-level exact match or F1 | Define normalization (dates, currency) up front |
| Q&A over documents | Correctness, faithfulness to sources, abstention rate | Separate retrieval metrics from answer metrics |
| Summarization, writing | Rubric score from human or calibrated judge | Pair with length and factuality checks |
| Agent task | Task success rate, steps, cost per task | Success must be checked by state, not by the agent's claim |
| Ranking, recommendation | NDCG, MRR, click or acceptance rate | Online metrics need an A/B test |
| Conversation | Resolution rate, escalation rate, user rating | Look at drop-offs, not only ratings |

## Guardrail metrics

Pick two or three that must not get worse:

- Safety: policy violation rate on an adversarial set
- Privacy: PII leak rate in outputs and logs
- Faithfulness: unsupported-claim rate
- Latency: p95 end to end
- Cost: dollars per successful task
- Fairness: metric gap across language, region or user group

## Thresholds

Write thresholds as decisions:

| Level | Meaning | Example |
|-------|---------|---------|
| Ship | Launch to the target audience | F1 at least 0.90 and unsupported claims under 2% |
| Pilot | Limited audience with human review | F1 at least 0.80 |
| Stop | Rescope or cancel | F1 below baseline plus 0.05 after the spike |

Tie each level to the cost of errors. If a false accept is ten times worse than a false reject, set the operating point on that ratio, not on F1.

## Sample size

For a pass-rate metric, the 95% interval half-width is about 1.96 times the square root of p(1-p)/n.

| Observed rate | n = 50 | n = 100 | n = 300 | n = 1000 |
|---------------|--------|---------|---------|----------|
| 0.90 | ±8.3 pts | ±5.9 pts | ±3.4 pts | ±1.9 pts |
| 0.80 | ±11 pts | ±7.8 pts | ±4.5 pts | ±2.5 pts |
| 0.50 | ±14 pts | ±9.8 pts | ±5.7 pts | ±3.1 pts |

To detect a change of delta between two systems on the same examples, you need enough examples that the paired interval excludes zero; start with `sample-size` in the plugin's check script and prefer paired comparisons.

```bash
python3 "${CLAUDE_PLUGIN_ROOT}/runtime/aisecheck.py" sample-size --baseline 0.80 --delta 0.05
```

Small differences need large sets. If the brief needs a 2-point gain at 90% accuracy, plan for thousands of examples or use paired tests on a smaller, harder set.

## Slices

Name the slices that matter before collecting data: language, input length, document type, user segment, channel, new versus returning, and any group where an error is more costly. Each slice needs enough examples to read.

## Budgets

| Budget | Write it as |
|--------|-------------|
| Latency | p50 and p95 end to end, plus time to first token for streamed UIs |
| Cost | Dollars per request and per month at expected volume and at 10x |
| Human review | Items per reviewer per day times reviewers available |
| Tokens | Input and output per request, with a hard cap |
| Freshness | Maximum age of retrieved data |

## Common mistakes

- Using accuracy on imbalanced data
- Averaging scores from different slices into one headline
- Setting the threshold after seeing the results
- Judging with the same model that generated the output, without calibration against humans
- Measuring "user satisfaction" without a control group
