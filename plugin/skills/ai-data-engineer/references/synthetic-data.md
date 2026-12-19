# Synthetic Data

Synthetic data is data written by a model or a program. It is cheap and fast. It is also biased toward what the generator already knows. Use it to fill gaps, then check it.

## Where it helps

| Use | Value |
|-----|-------|
| Cold start for evals | A first set before real traffic exists |
| Rare cases | Edge cases, adversarial inputs, safety scenarios |
| Privacy | Realistic data without real people |
| Augmentation | Paraphrases, translations, format variants |
| Fine-tuning | Distillation from a stronger model; instruction data |
| Retrieval testing | Questions generated from documents |

## Where it hurts

- A held-out eval written by the model you test measures agreement with itself.
- Generators produce samey, polite, grammatically perfect text; real users do not.
- Errors in generated labels become errors in your target.
- Training on a model's own outputs repeatedly can reduce diversity (model collapse risk).
- Licensing: some model terms limit using outputs to train other models. Read the terms.

## Methods

| Method | How | Notes |
|--------|-----|-------|
| Templates and programs | Fill templates with entities and rules | Fully controllable; low realism |
| Persona and scenario prompts | Generate by user type, intent and mood | Add noise and typos |
| Seed and expand | Start from real examples; ask for variations | Keep seeds out of the held-out set |
| Question from document | Generate questions with the answer span | Check answerability and difficulty |
| Evol or hard-case mining | Make examples harder step by step | Check labels still correct |
| Back-translation | Translate out and back | Cheap paraphrase |
| Adversarial generation | Attacks against the system | Pair with human red teaming |
| Teacher distillation | Strong model labels or writes answers | Verify a sample; respect terms |

## Pipeline

```text
spec (slices, counts) -> generate -> filter -> dedupe -> label check -> human audit -> tag "synthetic" -> release
```

### Generate with diversity controls

Vary: topic, intent, length, tone, language, difficulty, user expertise, format. Sample these attributes from a table, then ask the model to write one example per combination, instead of asking for "100 examples" in one call.

```python
import itertools, random

topics = ["refund", "late delivery", "wrong item", "invoice error"]
tones = ["polite", "angry", "terse", "confused"]
lengths = ["one line", "short paragraph", "long with details"]

def specs(n, seed=0):
    rnd = random.Random(seed)
    combos = list(itertools.product(topics, tones, lengths))
    rnd.shuffle(combos)
    return combos[:n]
```

### Filter

- Schema and format checks.
- Length and language checks.
- Reject near-duplicates (embedding similarity above a threshold).
- Reject cases the generator refused or hedged.
- For labeled data: verify labels with a second model or rules, and send disagreements to humans.

### Audit

Humans review a random sample (at least 100 rows): realism, label correctness, bias, harmful content, leakage of real personal data. Record the error rate. If the error rate is above your bar, fix the generator prompt, not the rows.

## Measuring quality

| Metric | Method |
|--------|--------|
| Realism | Blind test: can reviewers tell synthetic from real? Compare feature distributions (length, vocabulary) |
| Diversity | Distinct n-grams, embedding spread, cluster counts |
| Label accuracy | Human audit on a sample |
| Difficulty | System score on synthetic versus real; a large gap signals synthetic is easier |
| Utility | Train or tune on synthetic and test on real; measure the lift |

## Rules for evals

1. Use synthetic data for dev sets and coverage tests.
2. Keep the held-out set mostly real, human-labeled data.
3. If the held-out set includes synthetic rows, tag them, report scores with and without, and have humans check every label.
4. Use a different model family to generate and to judge where possible.
5. Never include in the eval set data that the system under test generated.

## Rules for training

1. Mix with real data; track the share.
2. Filter aggressively; quality beats volume.
3. Hold out real data to check that the model improves on real inputs.
4. Keep generation prompts and model versions in the dataset card.
5. Check for memorized real personal data in generated text.

## Safety data

For red-team and safety sets, generate attack variants from human-written seeds, store them with restricted access, and follow your policy on harmful content handling. Include benign look-alikes to measure over-refusal.
