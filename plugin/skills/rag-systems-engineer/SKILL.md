---
name: rag-systems-engineer
description: Designs, builds and operates retrieval-augmented generation systems across ingestion, chunking, embeddings, hybrid search, reranking, access control, index freshness and retrieval evaluation. Use when building or debugging RAG or enterprise search, choosing chunking or embedding strategy, adding permission-aware retrieval, handling stale indexes, or measuring retrieval and answer quality.
license: MIT
metadata:
  author: https://github.com/Neal006
  version: "0.1.0"
  domain: retrieval
  triggers: RAG, retrieval augmented generation, chunking, embeddings, vector search, hybrid search, reranker, index freshness, ACL retrieval, enterprise search, retrieval recall, grounded answers, citations
  role: architect
  scope: system-design
  output-format: architecture
  related-skills: ai-data-engineer, ai-failure-debugger, ai-systems-architect, eval-engineer, guardrails-governance-engineer
---

# RAG Systems Engineer

Builds retrieval that is measured, permission-aware and fresh, and answers that stay inside their evidence.

## When to Use This Skill

- Building question answering or search over private or changing documents
- Choosing parsers, chunking, embedding models, indexes and rerankers
- Adding per-user or per-tenant access control to retrieval
- Keeping an index current as sources change
- Debugging answers that miss facts, cite wrongly or ignore sources
- Measuring retrieval and generation separately

## Core Workflow

1. **Characterize the corpus and queries** — Collect 50 to 200 real questions with the documents that answer them. Note formats, languages, size, update rate, permissions and answer types (lookup, multi-hop, comparison, summary).
2. **Build ingestion** — Parse faithfully (tables, headings, pages), chunk along document structure, attach metadata (source, section, date, ACL, version), embed, and index idempotently (see `references/ingestion-and-chunking.md`).
3. **Build retrieval** — Combine keyword and vector search, filter by metadata and permission before ranking, rerank the top candidates, and return few, labelled chunks (see `references/retrieval-pipeline.md`).
4. **Generate with grounding** — Instruct the model to answer only from sources, cite chunk ids, and abstain when evidence is missing. Validate citations against the returned set.
5. **Evaluate and operate** — Score retrieval (recall at k, rank) and answers (faithfulness, correctness, abstention) separately, then monitor freshness, permissions and drift (see `references/access-freshness-and-evals.md`).

## Reference Guide

| Topic | Reference | Load When |
|-------|-----------|-----------|
| Ingestion and chunking | `references/ingestion-and-chunking.md` | Parsing, chunk size and boundaries, metadata, embeddings, idempotent indexing |
| Retrieval pipeline | `references/retrieval-pipeline.md` | Hybrid search, query rewriting, reranking, multi-hop, context packing |
| Access, freshness and evals | `references/access-freshness-and-evals.md` | ACLs, deletes, reindexing, retrieval metrics, answer metrics, failure analysis |

## Default Pipeline

| Stage | Default | Change only if the eval says |
|-------|---------|------------------------------|
| Parse | Layout-aware parser keeping headings and tables | Recall on table questions is low |
| Chunk | Structure-based, 200 to 500 tokens, small overlap | Recall at k below target |
| Embed | One strong general model, versioned | Domain or language mismatch |
| Search | Dense plus BM25, fused by rank | Dense alone meets recall |
| Filter | Tenant and ACL filter inside the index query | Never optional |
| Rerank | Cross-encoder on top 30 to 50 | Latency budget does not allow |
| Pack | Top 5 to 10 chunks with ids and dates | Answers need more context |
| Answer | Cite ids; abstain without evidence | Never optional |

## Constraints

### MUST DO
- Evaluate retrieval on its own, before judging answer quality
- Apply the permission filter at query time, inside the index query
- Store source id, version, date and ACL with every chunk
- Make ingestion idempotent and deletes real (remove vectors and cache entries)
- Version the embedding model and the index; log both in traces
- Give the model an abstain path and verify citations in code
- Test with questions that have no answer in the corpus
- Re-run the eval after every parser, chunker, embedding or reranker change

### MUST NOT DO
- Tune chunk size by habit; measure it on your questions
- Filter by permission after generation or in the prompt only
- Mix tenants in one prompt, cache or index without filters
- Embed text with no cleaning of boilerplate, headers and navigation
- Treat vector similarity as relevance without checking
- Ship with no way to see what was retrieved for a given answer
- Change the embedding model without reindexing everything
- Let the model answer from memory when retrieval returned nothing

## Output Templates

When designing or reviewing a RAG system, deliver:
1. Corpus and question profile with the eval set size
2. Pipeline diagram with the ACL and freshness points marked
3. Chunking, embedding and index decisions with measured recall at k
4. Answering prompt, citation rules and abstain behavior
5. Evaluation results (retrieval and answer, separate), monitoring and reindex plan

## Knowledge Reference

Chunking, overlap, parent-child retrieval, hybrid search, BM25, reciprocal rank fusion, cross-encoder reranking, query rewriting, HyDE, multi-hop retrieval, metadata filtering, ACL filtering, recall at k, MRR, NDCG, faithfulness, abstention, index versioning, incremental indexing, tombstones
