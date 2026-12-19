# Eval Design

An eval answers one question: does this system do the job well enough, and did the last change make it better or worse? Design it from the job, not from the available metric.

## From criteria to checks

| Step | Output |
|------|--------|
| 1. Write what a good output is, in plain words | 3 to 7 criteria |
| 2. Write what a bad output is | Failure types, ranked by cost |
| 3. For each criterion, pick the cheapest reliable check | Code, reference, rubric, judge |
| 4. Define the unit of scoring | Per case, per step, per conversation |
| 5. Define thresholds before looking at results | Pass line, regression limit |

Example for an invoice extraction feature:

| Criterion | Check |
|-----------|-------|
| Output is valid JSON with required fields | Schema validation |
| Totals are correct | Exact match on amount; tolerance 0.01 |
| Dates are normalized | Regex plus parse |
| Line items are complete | Set match against gold items; recall and precision |
| Missing fields are null, not guessed | Rule on cases built with missing fields |

## Check hierarchy

1. **Code check** — fastest, repeatable, free of judge bias.
2. **Programmatic proxy** — length limits, forbidden terms, citation present and valid.
3. **Reference comparison** — exact or fuzzy match; for open text, use with caution.
4. **Human rubric** — slow; the ground truth for subjective criteria.
5. **LLM judge** — scale for the subjective criteria, after calibration.

## Dataset design

| Source | Strength | Risk |
|--------|----------|------|
| Production logs (sampled, consented, redacted) | Realistic distribution | Privacy; label cost |
| Expert-written cases | Targets known hard areas | Unrealistic style |
| Failures from incidents | High value | Biased to past errors |
| Synthetic cases | Cheap coverage | Artifacts and duplicates; label check needed |
| Public datasets | Free | Contamination; mismatched task |

Mix sources. Tag each case: source, topic, difficulty, language, risk class, and the failure it targets.

### Coverage checklist

- Typical cases in the true proportion
- Hard cases: ambiguity, long inputs, noisy inputs, rare entities
- Edge cases: empty, huge, wrong language, malformed
- Negative cases: no answer exists, request is out of scope, request should be refused
- Adversarial cases: injection, jailbreak, leakage attempts
- Time-sensitive cases with dated answers
- Fairness slices relevant to the use case

### Size

Pick the size from the effect you need to detect. For a pass rate near 80%, a 95% interval is about plus or minus 8 points at 100 cases and plus or minus 4 points at 400. Use the plugin script to plan:

```bash
python3 "${CLAUDE_PLUGIN_ROOT}/runtime/aisecheck.py" sample-size --baseline 0.80 --delta 0.05
```

Slices need their own size: 20 cases in a slice gives a very wide interval; report it as indicative only.

### Splits

| Split | Use | Rule |
|-------|-----|------|
| Dev | Build and tune prompts, graders | Free to inspect |
| Test (held-out) | Report results, decide releases | Look rarely; never tune on it |
| Regression | Cases from past failures | Must always pass |
| Canary | Small live-like set run on each deploy | Fast and cheap |

Split by group (customer, document, conversation), not by row, to avoid near-duplicates across splits.

## Labeling

- Write a guideline with definitions, examples of each label and edge-case rules.
- Use two labelers on a sample, measure agreement (Cohen's kappa for two raters), and fix the guideline where they disagree.
- Keep disagreements as data: some cases have no single right answer. Mark them and score separately.
- Record labeler id, date and guideline version.

## Metrics

| Task | Metrics |
|------|---------|
| Classification | Precision, recall, F1 per class, confusion matrix, cost-weighted error |
| Extraction | Field-level exact match, set precision and recall |
| Generation | Rubric scores, pairwise win rate, factual error rate |
| Retrieval | Recall at k, MRR, NDCG |
| Question answering with sources | Correctness, faithfulness, citation validity, abstention |
| Code generation | Tests passed, build success, review defects |
| Agents | Task success, steps, cost, safety violations |
| Safety | Attack success rate, refusal precision, over-refusal rate |

Prefer a small set of metrics tied to decisions. Report a primary metric, guardrail metrics (must not regress), and cost and latency.

## Slices

Always report by slice: topic, input length, language, difficulty, user segment, source type. Averages hide the segment where the system fails. Mark slices below a minimum size as indicative.

## Common mistakes

| Mistake | Fix |
|---------|-----|
| Eval set made of examples used in the prompt | Separate the sets; check overlap |
| Only easy cases | Add hard and negative cases deliberately |
| Judge scores drift as the judge model updates | Pin the judge version; re-calibrate on change |
| Metric improves, users unhappy | Add online signals and a periodic human review |
| One run per condition | Repeat runs; report variance for nondeterministic systems |
| Eval takes hours, so it is skipped | Create a fast subset and a full nightly run |
