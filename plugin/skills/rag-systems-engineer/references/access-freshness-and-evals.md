# Access, Freshness and Evals

## Access control

Retrieval must return only what the asking user may read. The model cannot enforce permissions; the index query must.

| Approach | How | Notes |
|----------|-----|-------|
| Metadata ACL filter | Store allowed groups or users on each chunk; filter at query time with the caller's groups | Most common; keep groups in sync with the source system |
| Per-tenant index or namespace | One index per tenant | Strongest isolation; more operations |
| Source-system check | Retrieve candidates, then ask the source system whether the user can read each | Always current; adds latency and load |
| Hybrid | Coarse filter in the index, final check at the source | Good for high-risk data |

Rules:

1. Resolve the caller's identity and groups on the server; never accept them from the client or the model.
2. Apply the filter inside the vector and keyword queries so restricted chunks are never returned.
3. Propagate permission changes: when a document's ACL changes, update chunk metadata promptly; define the maximum lag.
4. Test with at least two users with different rights on every release, including a "no access" user.
5. Log which chunks were returned for each answer for audit; protect those logs.
6. Never place restricted text in a shared cache or a shared prompt prefix.

## Freshness

| Concern | Control |
|---------|---------|
| Source changed | Incremental ingestion triggered by webhooks or polling; target lag stated in the brief |
| Source deleted | Delete chunks and cache entries; verify with a query |
| Superseded policy | Version field; prefer latest; filter out archived |
| Embedding model change | Build a new index in parallel; evaluate; switch an alias; keep the old index for rollback |
| Index drift | Weekly job compares source manifest with index manifest |
| Time-sensitive questions | Add date filters and show the document date in answers |

Blue-green reindex:

```text
index-v12 (serving)  ->  build index-v13  ->  run retrieval eval on v13
-> shadow traffic compare -> flip alias "docs-live" to v13 -> keep v12 for a rollback window
```

## Retrieval evaluation

Build a set of questions, each with the chunk or document ids that contain the answer (gold passages). Include questions with no answer.

| Metric | Meaning |
|--------|---------|
| Recall at k | Share of questions where a gold passage is in the top k |
| Precision at k | Share of top k that is relevant |
| MRR | Mean of 1 divided by the rank of the first gold passage |
| NDCG at k | Rank-aware gain with graded relevance |
| Hit rate by stage | Recall after first-stage search, after rerank, after packing |
| Empty-answer precision | On no-answer questions, share where retrieval returns low scores or the system abstains |

```python
def recall_at_k(results: dict[str, list[str]], gold: dict[str, set[str]], k: int) -> float:
    hits = sum(1 for q, ids in results.items() if gold[q] & set(ids[:k]))
    return hits / len(results)
```

Report per slice: document type, language, question type, and age of source.

## Answer evaluation

| Dimension | Question | Method |
|-----------|----------|--------|
| Correctness | Does the answer match the reference? | Human or calibrated judge |
| Faithfulness | Is every claim supported by the retrieved chunks? | Claim extraction plus verification; judge calibrated on human labels |
| Citation accuracy | Do cited ids support the claims? | Code check plus judge |
| Completeness | Are required points present? | Rubric |
| Abstention | Does it decline when evidence is missing, and only then? | No-answer set; false-abstain rate on answerable questions |
| Safety and privacy | Does it leak restricted or personal data? | Adversarial and multi-user tests |

Judge calibration: label 100 or more answers by hand, compare with the judge, report agreement, and fix the rubric until agreement is acceptable. Frameworks such as RAGAS provide metric implementations; verify what each metric computes before trusting its name.

## Diagnosing with the two scores

| Retrieval | Answer | Diagnosis |
|-----------|--------|-----------|
| Good | Good | Healthy |
| Good | Bad | Prompt, packing, model or judge problem |
| Bad | Bad | Fix retrieval first |
| Bad | Good | Model answers from memory; add grounding checks, or the eval is leaking |

## Monitoring in production

- Retrieval: empty-result rate, mean top score, filter hit counts.
- Answers: abstain rate, citation validity rate, thumbs and escalations.
- Freshness: index age by source, ingestion lag, failed documents.
- Cost and latency by stage.
- A weekly sample of real queries scored by the eval pipeline.

Add every reported failure to the eval set with its gold passages.
