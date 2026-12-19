# Statistics for Claims

Most AI quality claims compare two systems on the same items. Use the paired structure; it needs fewer examples than comparing two separate averages.

## Pick the test

| Situation | Method |
|-----------|--------|
| One system, pass or fail per item | Wilson interval for the pass rate |
| Two systems, same items, pass or fail | McNemar exact test, or paired bootstrap on the difference |
| Two systems, same items, numeric scores | Paired bootstrap on the mean difference; Wilcoxon signed-rank as a check |
| Two systems, different items | Two-proportion test or unpaired bootstrap; expect wide intervals |
| Many variants against one baseline | Correct for multiple comparisons (Holm or Bonferroni) |
| Stochastic system | Repeat runs; report the spread across runs and items |

## Wilson interval (pass rate)

```python
from math import sqrt

def wilson(successes: int, n: int, z: float = 1.96) -> tuple[float, float]:
    if n == 0:
        return (0.0, 1.0)
    p = successes / n
    denom = 1 + z**2 / n
    centre = (p + z**2 / (2 * n)) / denom
    half = z * sqrt(p * (1 - p) / n + z**2 / (4 * n**2)) / denom
    return (centre - half, centre + half)
```

## Paired bootstrap (difference)

```python
import random

def paired_bootstrap(a: list[float], b: list[float], iters: int = 10000, seed: int = 0):
    assert len(a) == len(b)
    rng = random.Random(seed)
    n = len(a)
    diffs = [x - y for x, y in zip(a, b)]
    means = []
    for _ in range(iters):
        sample = [diffs[rng.randrange(n)] for _ in range(n)]
        means.append(sum(sample) / n)
    means.sort()
    return sum(diffs) / n, means[int(0.025 * iters)], means[int(0.975 * iters)]
```

The plugin's `aisecheck.py compare` command does this for two result files.

## How to read the result

| Interval for (candidate minus baseline) | Reading |
|-----------------------------------------|---------|
| Entirely above the minimum useful gain | Improvement supported |
| Above zero but includes less than the useful gain | Real but maybe too small to matter |
| Includes zero | Inconclusive; do not claim a win or a loss |
| Entirely below zero | Regression supported |

State the minimum useful gain before the run. A tiny but "significant" gain on a huge set may not matter.

## Common errors

| Error | Why it misleads | Fix |
|-------|-----------------|-----|
| Reporting a point estimate only | Hides how noisy it is | Always give the interval and n |
| n under 100 for a few-point claim | Interval is wider than the effect | Use a larger set or a harder, paired set |
| Choosing the best of many runs | Selection bias | Pre-register the run; report the mean across runs |
| Testing many prompts and reporting the winner | The winner is partly luck | Confirm on a fresh test set |
| Averaging across slices | Simpson's paradox: a gain overall, a loss in each slice, or the reverse | Report slices and weights |
| Comparing different judges or settings | Differences come from the setup | Hold judge, decoding and budget fixed |
| Treating LLM judge scores as exact | Judges have bias and noise | Calibrate against human labels first |
| Ignoring repeated items from the same user | Items are not independent | Cluster the bootstrap by user or document |

## Judge bias checks

- **Position bias.** Swap the order of A and B; preference should not flip.
- **Verbosity bias.** Compare scores after length-matching or controlling for length.
- **Self-preference.** A model may favor its own style; use a different judge family or human spot checks.
- **Agreement with humans.** Label 100 or more items by hand; report agreement (Cohen's kappa) and the confusion matrix.

## Multiple comparisons

If you try k variants and report the best, the chance of a false win grows with k. Holm: sort p-values, compare the smallest to alpha/k, the next to alpha/(k-1), and so on. Better: confirm the winner on a fresh set.

## Writing the verdict

Use the interval in the sentence: "Candidate improves exact match by 3.1 points (95% CI 0.8 to 5.4, n=420, paired). The gain exceeds the 2-point minimum only at the upper half of the interval; treat as likely but unconfirmed."
