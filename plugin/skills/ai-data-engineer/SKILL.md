---
name: ai-data-engineer
description: Builds datasets for AI systems, covering data collection, labeling guidelines, annotation quality, synthetic data, deduplication, splits, contamination checks, privacy and dataset versioning. Use when creating eval or fine-tuning datasets, writing labeling guidelines, generating synthetic examples, measuring annotator agreement, fixing noisy labels, or tracing data lineage.
license: MIT
metadata:
  author: https://github.com/Neal006
  version: "0.1.0"
  domain: evaluation
  triggers: dataset, labeling, annotation, labeling guideline, synthetic data, data quality, deduplication, train test split, inter-annotator agreement, data versioning, data lineage, noisy labels, fine-tuning data, eval dataset
  role: engineer
  scope: implementation
  output-format: code
  related-skills: ai-claims-auditor, eval-engineer, guardrails-governance-engineer, model-adaptation-engineer, rag-systems-engineer
---

# AI Data Engineer

Builds datasets that are representative, correctly labeled, free of leaks and traceable. A model or an eval is only as good as its data.

## When to Use This Skill

- Creating a dataset for evals, fine-tuning or retrieval testing
- Writing labeling guidelines and running annotation
- Generating synthetic data safely
- Cleaning, deduplicating and splitting data
- Checking contamination and privacy
- Versioning datasets and recording lineage

## Core Workflow

1. **Specify the data need** — State the task, the target distribution, the use (eval, training, retrieval gold), the size needed and the privacy limits (see `references/dataset-construction.md`).
2. **Collect and sample** — Draw from real sources with consent and redaction; stratify by slice; add hard, rare and negative cases.
3. **Label with a guideline** — Write definitions, examples and edge-case rules; label with trained people; measure agreement and fix the guideline (see `references/labeling-and-guidelines.md`).
4. **Add synthetic data carefully** — Use synthetic data to cover gaps, never as the only eval, and always check quality and diversity (see `references/synthetic-data.md`).
5. **Clean, split and version** — Deduplicate, split by group, check leakage between splits and against prompts and public data, then write a dataset card and a version.

## Reference Guide

| Topic | Reference | Load When |
|-------|-----------|-----------|
| Dataset construction | `references/dataset-construction.md` | Sourcing, sampling, cleaning, dedup, splits, privacy, versioning, dataset cards |
| Synthetic data | `references/synthetic-data.md` | Generation methods, quality filters, diversity, risks, validation |
| Labeling and guidelines | `references/labeling-and-guidelines.md` | Guidelines, annotation workflow, agreement, label noise, active learning |

## Dataset Quality Gates

| Gate | Check | Fail action |
|------|-------|-------------|
| Representativeness | Slice proportions compared with production | Resample |
| Label quality | Agreement and audit error rate meet the bar | Revise guideline, relabel |
| Duplicates | Near-duplicate rate within and across splits | Dedupe, regroup splits |
| Leakage | Overlap with prompts, few-shot examples, training data, public sets | Remove or mark |
| Privacy | PII scan and consent check | Redact or drop |
| Balance of difficulty | Easy, medium, hard share | Add hard cases |
| Documentation | Dataset card complete | Block release |

## Constraints

### MUST DO
- Write the guideline before labeling and revise it from disagreements
- Split by group (user, document, session), then check for near-duplicates across splits
- Keep a held-out set separate from anything used to tune prompts or train
- Record source, date, license, consent basis and processing for every dataset
- Redact personal data and secrets before data enters shared storage
- Label a sample twice and report agreement
- Mark synthetic rows and keep them out of the held-out set unless validated by humans
- Version datasets immutably and tie each eval run to a version
- Write a one-page datasheet for each dataset: purpose, size, slices, known gaps
- Re-check the split for leakage whenever new data is added

### MUST NOT DO
- Use production data without a legal and consent basis
- Let labelers see model predictions without recording it (anchoring)
- Train and evaluate on data from the same generator without checks
- Fix a failing eval by deleting hard cases
- Mix labeling guideline versions in one dataset without recording it
- Copy public benchmark items into private sets without checking contamination
- Store raw sensitive data in prompts, notebooks or chat tools
- Treat label noise as small without measuring it
- Relabel the held-out set to fit a new model's behavior

## Output Templates

When delivering a dataset, provide:
1. Dataset card: purpose, sources, size, slices, labeling method, agreement, known gaps, license, version
2. Guideline document with examples and edge-case rules
3. Splits and leakage report
4. Privacy review and redaction method
5. Scripts that rebuild the dataset from sources, with a checksum

## Knowledge Reference

Stratified sampling, group split, near-duplicate detection, MinHash, embedding dedup, contamination check, labeling guideline, inter-annotator agreement, Cohen's kappa, Krippendorff's alpha, adjudication, gold questions, label noise, active learning, synthetic data, self-instruct, dataset card, data lineage, PII redaction
