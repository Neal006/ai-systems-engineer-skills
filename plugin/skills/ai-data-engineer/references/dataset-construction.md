# Dataset Construction

A dataset is a product with an owner, a version and a spec. Build it like one.

## Dataset spec

| Field | Question |
|-------|----------|
| Purpose | Eval, fine-tuning, retrieval gold, or monitoring canary? |
| Task | What input leads to what output? |
| Population | Which users, documents, languages, time period? |
| Size | How many cases overall and per slice? |
| Label | What is the label, and who decides it? |
| Quality bar | Agreement, audit error rate, duplicate rate |
| Privacy | What personal data may appear, and how is it handled? |
| Owner and refresh | Who maintains it and how often? |

## Sources

| Source | Notes |
|--------|-------|
| Production logs | Best realism. Needs a legal basis, consent or notice, redaction and access control |
| Support tickets, documents | Realistic; remove personal data; check licenses |
| Expert writing | Good for hard cases; label the style difference from real traffic |
| Public data | Check license and contamination; may not match your task |
| Synthetic | See `synthetic-data.md` |
| Crowd or vendor | Needs guidelines and quality control; check vendor data handling |

Keep the source, collection date and license for every row.

## Sampling

- Define strata (topic, length, language, user type, difficulty) from production statistics.
- Sample proportionally for the "typical" set and oversample rare or risky strata for the "stress" set; keep the two sets separate so the typical set still estimates real-world performance.
- Include negative cases (no answer, out of scope, should refuse).
- Draw by time to test drift: train on older data, test on newer.

## Cleaning

| Step | Method |
|------|--------|
| Normalize | Unicode, whitespace, encodings |
| Remove junk | Empty, truncated, boilerplate, machine noise |
| Language ID | Tag and filter or keep by plan |
| Redact | Names, emails, phone numbers, ids, secrets; use tested detectors plus human spot checks |
| Validate schema | Required fields and types |
| Inspect | Read at least 100 random rows by eye before trusting any statistic |

## Deduplication

Exact duplicates: hash after normalization. Near-duplicates: MinHash with shingles or embedding similarity with a threshold chosen by looking at pairs.

```python
import hashlib, re

def norm(text: str) -> str:
    return re.sub(r"\s+", " ", text.lower()).strip()

def exact_key(text: str) -> str:
    return hashlib.sha256(norm(text).encode()).hexdigest()

def dedupe(rows):
    seen, out = set(), []
    for r in rows:
        k = exact_key(r["input"])
        if k not in seen:
            seen.add(k)
            out.append(r)
    return out
```

Dedupe within a split and across splits. Near-duplicates across train and test inflate scores.

## Splits

| Rule | Reason |
|------|--------|
| Split by group id (user, document, thread) | Avoid the same entity in both sets |
| Split by time when drift matters | Mimics deployment |
| Stratify by label and slice | Keep proportions stable |
| Freeze the test set early | Prevent tuning on it |
| Keep a separate regression set | Fixed failure cases |

Check after splitting: overlap by group id, near-duplicate rate across splits, and label distribution per split.

## Contamination and leakage

| Leak path | Check |
|-----------|-------|
| Eval items in prompts or few-shot examples | Compare normalized text and embeddings |
| Eval items in fine-tuning data | Dedupe against the training set |
| Eval answers in the retrieval index | Search the index for gold answers; exclude or mark |
| Public benchmark in pretraining data | Treat public benchmarks as possibly seen; prefer private sets |
| Labels created with the model under test | Note it; use another model or humans |
| Time leaks (future information) | Check dates against the prediction time |

Write a leakage report with counts and examples.

## Privacy

- Establish the legal basis and retention period before collection.
- Minimize: collect only fields the task needs.
- Redact before storage; keep the mapping (if any) in a separate, restricted place.
- Control access; log access to raw data.
- Do not paste raw data into third-party tools without approval and a data agreement.
- Honor deletion requests: keep lineage so deleted users' rows can be removed from all versions that allow it.

## Versioning and lineage

Use a dataset versioning tool or immutable files with checksums.

```yaml
# datasets/support-qa/v7/card.yaml
name: support-qa
version: v7
created: 2026-12-10
purpose: held-out eval for support answer quality
sources:
  - {name: tickets-2026-q3, license: internal, consent: terms-of-service, rows: 1450}
  - {name: expert-hard-cases, license: internal, rows: 120}
processing: [normalize, redact-pii@2.1, dedupe-exact, dedupe-near@0.92]
splits: {dev: 600, test: 400, regression: 85}
labels: {guideline: guide@v4, agreement_kappa: 0.72, audit_error_rate: 0.03}
known_gaps: [few Hindi cases, no voice transcripts]
checksum: sha256:...
```

Every eval run and training run records the dataset version. Never edit a released version; publish a new one with a changelog.

## Dataset card

Include: purpose, sources, collection method, size and slices, label method and quality, splits, privacy handling, license, known biases and gaps, intended and prohibited uses, owner, version history. Missing sections block release.
