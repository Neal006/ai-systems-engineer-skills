# Leakage and Contamination

Leakage means information about the test set reached the system before the test. It inflates scores and does not transfer to new inputs. LLM systems leak through more paths than classic ML.

## Leakage paths

| Path | How it happens | How to check |
|------|----------------|--------------|
| Few-shot examples | Eval items copied into the prompt as examples | Hash-match eval inputs against every prompt file and template |
| Retrieval index | The answer document, or the eval item itself, is indexed | Query the index with each eval question; look for exact or near-duplicate hits at rank 1 |
| Fine-tuning data | Train split overlaps with test split, or paraphrases of test items | Dedup train against test with exact and near-duplicate matching (n-gram or embedding) |
| Prompt tuning on the test set | Prompts iterated against the same set that is reported | Count prompt revisions against the set; require a held-out set never used for tuning |
| Pretraining contamination | Public benchmark appears in model training data | Prefer private, recent or newly written items; compare with a rewritten variant |
| Judge leakage | The judge sees the reference answer in a way the generator did not, or the rubric is copied from test items | Inspect the judge prompt |
| Label leakage | A feature or field in the input reveals the label | Remove each field in turn and see whether the score collapses |
| Time leakage | Test items come from before the data the model or index was built on | Split by time; test on later data |
| Tool or cache leakage | A cache or memory holds earlier answers to the same questions | Clear caches; run with fresh state |

## Dataset hygiene rules

1. Keep three sets: **dev** (iterate freely), **test** (report; touch rarely), and a small **canary** (never shown to anyone building the system).
2. Record a hash of each eval item. Fail the build if any hash appears in prompts, training data or the index.
3. Split by entity (customer, document, session), not by row, so near-duplicates stay on one side.
4. Refresh part of the test set regularly with new real traffic.
5. Log how many times each set was evaluated; treat heavy use as tuning.

## Quick contamination probes

- **Completion probe.** Give the model the first half of a benchmark item and see whether it completes the rest verbatim.
- **Rewrite probe.** Rewrite 50 test items with the same meaning and different wording. A large score drop suggests memorization.
- **Canary string.** Add a unique token to private datasets so leaks into training sets can be detected later.
- **Order probe.** Shuffle answer options; scores that depend on option order point to artifacts.

## Python: find test items in prompts

```python
import hashlib, pathlib, re

def norm(text: str) -> str:
    return re.sub(r"\s+", " ", text.strip().lower())

def digest(text: str) -> str:
    return hashlib.sha256(norm(text).encode()).hexdigest()

def leaked(eval_inputs: list[str], root: str) -> list[str]:
    hashes = {digest(t): t for t in eval_inputs}
    hits = []
    for path in pathlib.Path(root).rglob("*"):
        if path.suffix not in {".txt", ".md", ".json", ".jsonl", ".yaml", ".yml", ".py", ".ts"}:
            continue
        body = norm(path.read_text(errors="ignore"))
        for h, original in hashes.items():
            if norm(original) in body:
                hits.append(f"{path}: {original[:60]}")
    return hits
```

Exact matching misses paraphrases; add embedding similarity above a high threshold for fine-tuning data checks.

## Findings to write

| Finding | Evidence to cite | Impact |
|---------|------------------|--------|
| Test input found in few-shot examples | Path of prompt file and eval row id | Score inflated; rerun without it |
| Eval item present in index at rank 1 | Query and returned chunk id | Retrieval metric inflated |
| Dev and test share customers | Entity overlap count | Optimistic by an unknown amount |
| Same set used for 40 prompt revisions | Run log count | Selection bias; need fresh test set |

## Safe statements

- "Scores are on a public benchmark that may be in training data; treat as a screening signal only."
- "The test set was used for tuning; the number is an upper bound."
- "No overlap found by exact and near-duplicate matching at threshold X; paraphrase leakage not excluded."

## Checks you can run in an hour

1. Hash every test input and search the prompt files, few-shot examples, index and training files for exact matches.
2. Embed the test inputs and look for near matches above a similarity threshold in the same places. Read the top 20 pairs by hand.
3. Check that the dev and test splits do not share a customer, a document, a session or a time window.
4. Count how many times the test set was scored. Each full run that led to a change is a use.
5. Ask the model for the next lines of a few test items. A verbatim or near-verbatim answer is a sign the item was seen in training; it does not prove the result is wrong, so report it as a risk.
6. Compare the score on old public items with the score on new items you wrote yourself. A large drop is the signal to trust the new set.
