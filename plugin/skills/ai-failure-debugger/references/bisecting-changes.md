# Bisecting Changes

When quality regressed, there is a good state and a bad state. Find the smallest change between them that flips the result. In AI systems the changes are not only code.

## What can change

| Axis | Examples | Where to find the version |
|------|----------|---------------------------|
| Code | App logic, parsers, orchestration | Git commit |
| Prompt | System text, templates, few-shot examples | Prompt registry or file hash |
| Model | Provider snapshot, alias target, parameters | Model id in the response, config |
| Retrieval | Index build, embedding model, chunking, filters | Index version in traces |
| Data | Source documents, labels, user mix | Ingestion logs, dataset hash |
| Tools | API versions, schemas, permissions | Tool version, API changelog |
| Infrastructure | Region, provider routing, caching, timeouts | Gateway config |
| Evaluation | Dataset, judge model, rubric | Eval config hash |

Many regressions come from an axis nobody thought changed: an alias moved to a new snapshot, the index was rebuilt, a template variable became empty.

## Procedure

1. Fix a small, reliable failing set (10 to 50 cases) with a known-good score.
2. Write the diff between good and bad state across **all** axes. If you cannot, add the missing version logging and wait for the next occurrence.
3. Order the differences by suspicion and by cost to test.
4. Test one difference at a time: apply the bad value to the good system, or the good value to the bad system. Run the set with enough repeats to see the rate.
5. When a single change reproduces the drop, confirm in the other direction (revert it in the bad system and see recovery).
6. If no single change explains it, test pairs; interactions are real.

## Bisect harness sketch

```python
import itertools, json, statistics

AXES = {
    "prompt": ["v41", "v42"],
    "model": ["snapshot-a", "snapshot-b"],
    "index": ["2026-10-01", "2026-11-01"],
}

def run_suite(config: dict, cases: list[dict], repeats: int = 5) -> float:
    scores = []
    for case in cases:
        for _ in range(repeats):
            scores.append(score(run_system(config, case["input"]), case))  # your functions
    return statistics.mean(scores)

def factorial(cases):
    results = {}
    for combo in itertools.product(*AXES.values()):
        cfg = dict(zip(AXES.keys(), combo))
        results[json.dumps(cfg, sort_keys=True)] = run_suite(cfg, cases)
    return results
```

With three axes and two values each, the full factorial is eight runs: cheap, and it shows interactions. Use it before any manual guessing.

## Reading the result table

| Pattern | Meaning |
|---------|---------|
| Only one axis flips the score | That axis is the cause |
| Two axes each partly flip it | Both contribute; fix both or isolate the interaction |
| All cells equal within noise | The regression is not in these axes; check inputs and the evaluator |
| Score differs across repeats of the same cell | Nondeterminism dominates; raise repeats or fix settings first |

## Model changes

- Always log the **resolved** model id returned by the provider, not only the alias you requested.
- Keep the previous snapshot as a pinned fallback while it is available.
- When a provider announces deprecation, run the eval on the replacement before the cutover.
- Re-tune prompts per model; a prompt that works on one snapshot may lose a few points on another.

## Prompt changes

- Diff the prompt as sent, not the template, since variables and truncation change the final text.
- Revert prompt edits as whole versions, not line by line, unless you are testing a hypothesis about one line.
- Record the eval score next to each prompt version.

## Data and index changes

- Compare retrieval results for the failing queries between index versions: which chunks entered and left the top-k.
- Check duplicates, lost documents, changed chunk boundaries and re-embedded vectors from a new embedding model.
- For user-data drift, compare input features (length, language, topic mix) between good and bad weeks.

## Evaluation drift

If the score changed while outputs look the same:

- Re-score old outputs with the current judge, and new outputs with the old judge.
- Check dataset changes and label corrections.
- Check the judge model snapshot and prompt.

## Stop rule

After three hypotheses fail, stop experimenting. Write what is known, widen the diff (add axes), and ask whether the system lacks the logging it needs. Adding version logging is a valid outcome of a bisect.
