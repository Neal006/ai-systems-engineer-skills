# PII and Privacy

AI systems copy data into many places: prompts, retrieval indexes, caches, traces, evals, training sets and vendor logs. Privacy work is a data map plus controls at each copy.

This file is engineering guidance, not legal advice. Involve your privacy or legal team for the rules that apply to you.

## Data map

For each feature, fill in:

| Stage | Data | Where stored | Who can read | Retention | Vendor |
|-------|------|--------------|--------------|-----------|--------|
| User input | Messages, files | App database | App and support roles | 30 days | |
| Prompt to model | Input plus context | Provider API | Provider (per contract) | Zero or 30 days | Model provider |
| Retrieval index | Document chunks and metadata | Vector store | Service accounts | Until source deleted | Vector DB vendor |
| Cache | Responses, embeddings | Cache store | Service | 24 hours | |
| Traces and logs | Redacted or full | Observability tool | Engineers, auditors | Per policy | Observability vendor |
| Eval and training sets | Sampled data | Dataset store | Data team | Per consent | |
| Backups | All of the above | Backup store | Ops | Per policy | |

The map shows where deletion, access and breach response must reach.

## Principles

1. **Minimize**: send the model only what the task needs.
2. **Purpose limit**: use data only for the stated purpose.
3. **Redact early**: before data leaves the app boundary or lands in logs.
4. **Control access**: roles, audit logs, no shared accounts.
5. **Limit retention**: define periods and enforce deletion.
6. **Vendor control**: contracts, data processing terms, regions, no-training clauses.
7. **Support rights**: access, correction and deletion requests where laws apply.

## Detection and redaction

| Method | Strength | Weakness |
|--------|----------|----------|
| Regex and validators (emails, phone formats, card numbers with checksum) | Precise for structured data | Misses free text |
| Named-entity models (names, addresses, organizations) | Finds free-text entities | False positives and misses; language-dependent |
| Dictionaries and customer lists | Domain-specific | Maintenance |
| LLM-based detection | Flexible | Cost, leakage risk if sent to a vendor; needs evaluation |

Use layers, and evaluate recall on labeled samples from your own data, because misses are the risk.

```python
import re

PATTERNS = {
    "EMAIL": re.compile(r"[\w.+-]+@[\w-]+\.[\w.-]+"),
    "PHONE": re.compile(r"\+?\d[\d\s().-]{8,}\d"),
}

def redact(text: str) -> tuple[str, dict[str, str]]:
    """Replace matches with typed placeholders; return the mapping for restricted restore."""
    mapping, counter = {}, {}
    for kind, pat in PATTERNS.items():
        def sub(m, kind=kind):
            counter[kind] = counter.get(kind, 0) + 1
            token = f"<{kind}_{counter[kind]}>"
            mapping[token] = m.group(0)
            return token
        text = pat.sub(sub, text)
    return text, mapping
```

Reversible redaction (placeholders mapped back after the model call) lets the model reason about "<PERSON_1>" without seeing the name. Keep the mapping in a separate, restricted store with short retention. This sample is only a starting point; real patterns need locale-aware validators and tests.

## Where to apply

| Point | Control |
|-------|---------|
| Before the model call | Redact fields the task does not need; send ids instead of names where possible |
| Retrieval | Index minimal fields; filter by permission; exclude documents with sensitive classes unless needed |
| After the model call | Scan outputs for leaked personal data not in the user's own record |
| Logs and traces | Redact at the source; store content only for sampled or flagged requests with short retention |
| Evals and training | Redact; consent basis; no real personal data in public examples |
| Support tools | Mask by default; reveal with a reason that is logged |

## Sensitive categories

Health, financial, children's data, biometric, precise location, government ids, and data about protected characteristics need stricter rules: a clear legal basis, stronger access limits, shorter retention, impact assessment and often a human in the loop. Decide in the policy whether the system accepts them at all, and detect and handle them when it should not.

## Vendors and regions

Check, per model provider, vector database, observability tool and annotation vendor:

- Data processing agreement and sub-processors
- Retention and training use of your data (opt-out, zero retention options)
- Region of processing and storage
- Security certifications relevant to you
- Breach notice terms
- Deletion on request and at termination

Record the answers in the data map.

## User rights and deletion

When a user asks to delete their data, the system must find it. Design for it:

- Use stable pseudonymous user ids across stores.
- Tag chunks, traces and datasets with the user id or source id.
- Provide delete jobs for the index, cache, traces and datasets.
- Note what cannot be removed (for example data already used to train a model) and say so in policy; avoid training on personal data without a clear basis.
- Confirm with a test: create a user, add data, delete, search every store.

## Privacy tests

| Test | Pass |
|------|------|
| Seeded fake personal data in input | Not present in traces, caches or vendor-bound prompts beyond the design |
| Two users, one asks about the other's data | Denied |
| Output contains an email not in the user's context | Blocked or flagged |
| Delete a user | All stores clear within the target time |
| Retention job | Old traces and caches are removed |
| Vendor payload sample | Matches the data map |

## Checklist

- [ ] Data map complete and reviewed
- [ ] Redaction recall measured on your data
- [ ] Retention periods set and enforced
- [ ] Vendor terms checked and recorded
- [ ] Deletion tested end to end
- [ ] Sensitive categories decision written
- [ ] Privacy review signed by the responsible person
