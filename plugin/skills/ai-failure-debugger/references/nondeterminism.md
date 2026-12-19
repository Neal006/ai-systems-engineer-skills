# Nondeterminism

LLM systems vary between runs. Treat variation as a measurable property, not an annoyance. A fix is real only if the failure **rate** drops.

## Sources of variation

| Source | Notes |
|--------|-------|
| Sampling | Temperature, top-p and top-k add randomness by design |
| Provider batching and hardware | Floating-point order and batching can change outputs even at temperature 0 |
| Model snapshot changes | Aliases can move; hosted models can be updated |
| Tool and retrieval variation | Web results, time-dependent APIs, index updates, approximate nearest-neighbor search |
| Order effects | Reordered retrieved chunks, shuffled few-shot examples |
| Time and state | Prompts that include the date, memory, or a cache |
| Concurrency | Agents with parallel tools may finish in different orders |

Do not assume that temperature 0 or a seed parameter gives identical outputs. Treat seeds as best effort, and check the provider's current documentation for what it guarantees.

## Measure the rate

1. Run each failing case N times (10 is a start; use more for rare failures).
2. Report failures out of N with an interval.
3. Compare before and after with the same N and settings.

For a failure that occurs 1 time in 20, ten runs will often show zero. To be 95% sure that a fix reduced a 5% failure to below 1%, you need roughly 300 clean runs (the rule of three: 3 divided by 0.01).

## Make runs comparable

| Control | Practice |
|---------|----------|
| Decoding | Fix temperature and top-p in eval runs; use lower values for tasks that need consistency |
| Model | Pin the snapshot; log the resolved id |
| Inputs | Freeze retrieval results (record chunk ids) when testing generation |
| Tools | Record and replay tool responses for tests |
| Time | Inject a fixed date and time into prompts during tests |
| State | Start from a clean memory and cache |
| Order | Sort retrieved chunks deterministically for a test |

## Record and replay

Record the full conversation with model and tool results during a real run, then replay it:

- **Replay with recorded model outputs** to test downstream code (parsers, validators, UI).
- **Replay with recorded tool results** and a live model to test prompts against fixed evidence.
- **Replay live** to test everything, with repeats.

Store recordings with redaction; they may hold personal data.

## Reduce harmful variance

| Technique | Use when |
|-----------|----------|
| Lower temperature | Extraction, classification, format-sensitive work |
| Structured outputs and validators | Machine-consumed answers |
| Self-consistency (sample several, vote) | Reasoning tasks where cost allows |
| Canonicalization | Normalize outputs before comparison (case, whitespace, ordering of lists) |
| Caching by input hash | Same input should give same answer in a session; caution on staleness |
| Ensembles or verification step | High-stakes outputs |

Variation is useful in creative tasks. Specify which variance is acceptable.

## Flaky tests in CI

- Give each eval case a pass threshold across repeats (for example, at least 4 of 5) instead of requiring a single pass.
- Track per-case flake rate; cases that flip often are either ambiguous or at the edge of capability.
- Quarantine unstable cases to a separate suite rather than deleting them, and review monthly.
- Fail the build on the **suite-level** score interval, not on one case.

## Debugging a flaky agent

1. Save the trajectory of a failing run and a passing run.
2. Find the first step where they diverge (tool choice, argument, retrieval result).
3. Check what differed at that step: a different retrieval order, a tool timing, a sampling choice.
4. Fix at that step: stricter tool schema, clearer instruction, deterministic ordering, or a validator.

## Reporting

Always report: N, the failure count, the interval, the decoding settings, the model id, and the data versions. Without these, two numbers cannot be compared.

## Choosing the number of repeats

- If a case passes with probability p each time, all k runs pass with probability p to the power k. With p = 0.9 and k = 5 that is about 0.59, so a case that is "mostly fine" fails a five-run check about four times in ten.
- Use `pass@k` (at least one of k runs passes) for tasks where a retry is free, and `pass^k` (all k runs pass) for tasks where the user sees one run.
- Start with 3 to 5 repeats per case on failing and borderline cases only. Use one run on cases that always pass.
- Use `aisecheck.py compare` on the per-case results to see whether a change in pass rate is larger than run-to-run noise.
