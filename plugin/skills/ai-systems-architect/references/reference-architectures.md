# Reference Architectures

Starting shapes for common AI systems. Each is a default, not a mandate. Strip components the brief does not need.

## 1. Grounded Q&A over private documents

```mermaid
flowchart LR
  U[User] --> API[API + auth]
  API --> QR[Query rewrite]
  QR --> RET[Hybrid retrieval + ACL filter]
  RET --> RR[Rerank]
  RR --> GEN[LLM answer with citations]
  GEN --> VAL[Citation + schema validator]
  VAL --> U
  ING[Ingestion: parse, chunk, embed] --> IDX[(Index)]
  IDX --> RET
```

- Trust boundary: retrieved text is untrusted input to the generator.
- Must have: ACL filter at query time, citation check, "no answer" path, index version in every trace.
- Evals: retrieval recall@k, answer faithfulness, refusal correctness.

## 2. Structured extraction pipeline (batch)

| Stage | Component | Notes |
|-------|-----------|-------|
| Intake | Queue + object store | Idempotent job ids |
| Parse | OCR or layout parser, text normalizer | Keep page and bbox for provenance |
| Extract | LLM with JSON schema | One schema per document type; route by type first |
| Validate | Schema, business rules, cross-field checks | Failures go to repair, then human review |
| Review | Human queue for low confidence | Feeds back as labeled data |
| Sink | Database, audit log | Store input hash, model id, prompt version |

Use the batch API of the provider when latency is not user-facing. Cost drops; plan for hours of delay.

## 3. Copilot inside an application

- Context assembly service builds the prompt from app state, user permissions and retrieved content.
- Actions go through the same authorization layer as the UI. The model never receives a broader token than the user.
- Show proposed actions as a diff; require confirmation for writes and external effects.
- Evals: task success on recorded user sessions, action precision, confirmation rate.

## 4. Agent platform

| Layer | Responsibility |
|-------|----------------|
| Gateway | Auth, quotas, provider routing, caching, redaction |
| Orchestrator | Run loop, state store, checkpoints, budgets, cancellation |
| Tool layer | Typed tools, permission checks, sandboxed execution |
| Memory | Run state, long-term notes, retrieval over past runs |
| Observability | Trace per run and step, cost per run, replay |
| Controls | Approval queue, kill switch, rate and spend limits |

Runs are resumable: persist state after every tool result so a crash does not repeat side effects.

## 5. Real-time voice or streaming assistant

- Budget the pipeline: ASR, model first token, TTS first audio. Allocate each a share of the total target.
- Stream everywhere; cancel downstream work on interruption (barge-in).
- Keep a short-context fast path and a slower deep path; route by intent.

## 6. Classification or ranking at high volume

- Prefer a small model, an embedding plus classifier, or a distilled model over a frontier LLM call per item.
- Use the large model offline to label data, then distill. Monitor agreement between small and large models on a sample.

## Cross-cutting components

| Component | Why it exists |
|-----------|---------------|
| LLM gateway | One place for keys, retries, fallbacks, budgets, logging, provider switching |
| Prompt and model registry | Versioned artifacts with owners and eval results |
| Eval service | Runs suites on every change and on production samples |
| Trace store | Debugging, evals from production, cost accounting |
| Feature flags | Gradual rollout, instant rollback |
| Human review queue | Ground truth, safety net, training data |

## Multi-tenancy rules

- Tenant id is part of every cache key, index filter, trace and log line.
- Never mix tenant data in one prompt, one cache entry or one fine-tune.
- Per-tenant spend caps stop a noisy tenant from exhausting shared quota.
- Data residency decides provider region and index location before any other choice.

## Sizing a design

Write these numbers into the design, with the assumption behind each:

1. Requests per second at peak and per month.
2. Input and output tokens per request, split by step.
3. Cost per request and per month by model.
4. p50 and p95 latency per step and end to end.
5. Index size, growth rate and re-embed cost.
6. Human review volume and cost.
