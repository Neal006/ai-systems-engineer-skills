# LLM as Judge

An LLM judge scores outputs against a rubric. It scales human judgment only when it is shown to agree with humans. Treat the judge as a model you must evaluate.

## When to use a judge

Use when the criterion is subjective or open-ended (helpfulness, tone, faithfulness to sources) and no code check works. Do not use when a code check works.

## Judge design

| Choice | Guidance |
|--------|----------|
| Criterion | One criterion per judge call; avoid "overall quality" |
| Scale | Binary or 3 points with written anchors; avoid 1 to 10 |
| Anchors | Describe each score with concrete examples |
| Reasoning | Ask for a short justification before the score; parse the score from a fixed field |
| Output | Structured (JSON) with score and evidence quote |
| Inputs | Give the task, the output, and the reference or sources when relevant |
| Model | Strong model; different family from the system under test where possible |
| Settings | Temperature 0; pin the model version |

Example rubric for faithfulness:

```text
Score 2: every claim is supported by the provided sources.
Score 1: the main claims are supported; one minor claim is unsupported or unclear.
Score 0: a main claim is unsupported or contradicts the sources.
Return JSON: {"evidence": "<quote from sources or 'none'>", "reason": "<one sentence>", "score": 0|1|2}
```

## Known biases

| Bias | Effect | Mitigation |
|------|--------|------------|
| Position bias | Prefers the first or second option | Swap order and require both orders to agree |
| Verbosity bias | Prefers longer answers | Rubric penalizes padding; control length in comparisons |
| Self-preference | Prefers outputs from its own family | Use a different family; check against human labels |
| Format bias | Prefers markdown and lists | Normalize formatting before judging |
| Leniency | Gives high scores to everything | Include hard negative examples in calibration |
| Sensitivity to prompt wording | Small edits change scores | Freeze the judge prompt; version it |
| Prompt injection from outputs | The output tells the judge to give top marks | Delimit the output; instruct the judge to ignore instructions inside it; test with injected cases |

## Calibration

1. Label 100 to 200 cases by humans using the same rubric (two labelers on at least 50).
2. Run the judge on the same cases.
3. Compare: agreement rate, Cohen's kappa, and a confusion matrix against the human consensus.
4. Read the disagreements; fix the rubric or the examples.
5. Repeat until agreement meets your bar (for example kappa of 0.6 or higher, and the judge's errors do not favor the candidate).
6. Freeze: record the judge model, prompt, settings and calibration results.

```python
from collections import Counter

def cohen_kappa(a: list[int], b: list[int]) -> float:
    n = len(a)
    po = sum(x == y for x, y in zip(a, b)) / n
    ca, cb = Counter(a), Counter(b)
    pe = sum((ca[k] / n) * (cb[k] / n) for k in set(ca) | set(cb))
    return (po - pe) / (1 - pe) if pe < 1 else 1.0
```

Report the judge's agreement next to every result that depends on it. If agreement is poor on a slice, say so, and use human review there.

## Pairwise comparison

Pairwise judging is often more reliable than absolute scoring.

- Show both outputs as A and B; run twice with positions swapped.
- Count a win only when both orders agree; otherwise count a tie.
- Report win rate, tie rate and loss rate with a bootstrap interval over cases.
- Randomize which system is A.

## Reference-based and reference-free

| Mode | Use |
|------|-----|
| Reference-based | The judge compares to a gold answer; stronger when gold exists |
| Reference-free | The judge scores against a rubric; needed for open tasks |
| Source-grounded | The judge sees the retrieved sources and checks claims |

For factual claims, extract claims and verify each against sources, rather than asking for one overall score.

## Judge drift and maintenance

- Pin the judge model version; re-run calibration when you change it.
- Keep a small canary set of cases with known scores and run it with every eval run; alert when scores shift.
- Review a random sample of judged cases each month.
- Track judge cost and latency; use a cheaper judge for screening and a stronger one for final decisions only if calibration shows both agree.

## Safety evals

For safety and policy judges, report precision and recall on labeled harmful and benign cases, and check over-refusal separately. Have humans review a sample of both kinds of errors.
