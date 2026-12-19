# Labeling and Guidelines

Labels define the target. If two careful people disagree, the model cannot be "right". Fix the guideline before blaming the model.

## Guideline structure

| Section | Content |
|---------|---------|
| Purpose | What the labels are used for and who is affected by errors |
| Task | Exactly what the labeler decides |
| Definitions | Each label, with a one-line rule |
| Examples | At least 3 per label, including borderline ones, with the reason |
| Edge rules | What to do with ambiguity, missing context, multiple labels, unsafe content |
| Escalation | When to skip, flag or ask |
| Tools | How to use the labeling interface |
| Version | Number and change log |

Example rule: "Mark an answer **unsupported** if any factual claim cannot be found in the sources, even if the claim is true in the real world."

## Workflow

```text
draft guideline -> pilot (20 items, 2 labelers) -> compare -> revise
-> train labelers -> main labeling with 10-20% double-labeled
-> adjudicate disagreements -> audit sample -> release labels
```

Repeat the pilot until agreement is acceptable. Expect two or three rounds.

## Agreement metrics

| Metric | Use |
|--------|-----|
| Percent agreement | Quick check; inflated when one label dominates |
| Cohen's kappa | Two raters, categorical labels, corrected for chance |
| Fleiss' kappa or Krippendorff's alpha | More than two raters or missing data |
| Weighted kappa | Ordered scales |
| Span overlap (F1) | Extraction and annotation of text spans |

Rough reading of kappa (convention, not law): below 0.4 weak, 0.4 to 0.6 moderate, 0.6 to 0.8 substantial, above 0.8 strong. Pick the bar from the stakes and report the number, not only the word.

Look at the confusion matrix: which label pairs are confused? Those need clearer rules or examples.

## Disagreement is information

| Type | Handling |
|------|----------|
| Guideline unclear | Revise the guideline; relabel affected items |
| Labeler error | Feedback and training |
| Genuinely ambiguous item | Mark as ambiguous; keep a distribution of labels; score separately |
| Subjective preference | Use several labelers and report a distribution, not one truth |

Do not hide disagreement by forcing majority vote everywhere. Keep both the votes and the final label.

## Quality control

- **Gold questions:** insert items with known labels and track each labeler's accuracy.
- **Audit:** an expert re-labels a random sample (for example 5%) each batch; report the error rate.
- **Drift check:** compare each labeler's label distribution over time.
- **Timing:** very fast labelers may skip reading.
- **Feedback loop:** weekly review of hard items with labelers; update the guideline.
- **Blind labeling:** do not show model predictions unless the task is "review the prediction", and then record that mode, since it biases labels toward the prediction.

## Label noise

Estimate the noise rate from the audit. Noise affects both uses:

| Use | Effect | Response |
|-----|--------|----------|
| Eval | Caps the measurable accuracy; unreliable comparisons | Fix labels on the items that matter; report noise |
| Training | Hurts quality, especially with small data | Filter with confident-learning methods or model disagreement; relabel suspicious items |

Inspect items where a strong model and the label disagree most; many are label errors.

## Labeling LLM outputs

| Task | Practice |
|------|----------|
| Rubric scoring | Separate criteria; anchored scale; ask for evidence |
| Pairwise preference | Randomize order; allow ties and "both bad" |
| Error tagging | A taxonomy with examples (hallucination, omission, wrong format, unsafe) |
| Red team review | Reviewers need support and limits for harmful content exposure |

Label the same items with the human rubric that the LLM judge will use, so the judge can be calibrated later.

## Active learning

When labels are expensive, choose what to label next:

- Uncertain items (low confidence or disagreement between models)
- Items from slices with poor coverage
- Items near the decision boundary
- Failures from production

Keep a random sample labeled as well, so estimates stay unbiased.

## People and process

- Pay fairly and give clear instructions and support; rushed, underpaid labeling produces poor labels.
- Tell labelers how their work is used.
- Limit exposure to harmful content and offer opt-outs and breaks.
- Check vendor data handling, confidentiality and location rules.
- Keep labeler ids pseudonymous in the dataset.

## Release checklist

- [ ] Guideline version recorded and attached
- [ ] Agreement reported (metric, sample size, per label)
- [ ] Audit error rate reported
- [ ] Ambiguous items marked
- [ ] Gold and calibration items excluded from the final eval or noted
- [ ] Labeler instructions and tools archived
