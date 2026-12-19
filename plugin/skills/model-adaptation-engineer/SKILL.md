---
name: model-adaptation-engineer
description: Decides whether and how to adapt a model, covering prompting versus retrieval versus fine-tuning, supervised fine-tuning, LoRA and QLoRA, preference tuning, distillation and quantization, with evals before and after. Use when considering fine-tuning, training a small model for a narrow task, building SFT or preference data, shrinking a model for cost or latency, or checking that an adapted model really beats a prompted baseline.
license: MIT
metadata:
  author: https://github.com/Neal006
  version: "0.1.0"
  domain: models
  triggers: fine-tuning, SFT, LoRA, QLoRA, DPO, preference tuning, distillation, quantization, model adaptation, small model, catastrophic forgetting, training data for LLM, RLHF, adapter, merge models
  role: engineer
  scope: implementation
  output-format: code
  related-skills: ai-data-engineer, ai-release-engineer, eval-engineer, inference-serving-engineer
---

# Model Adaptation Engineer

Changes the model only when cheaper levers fail, and proves the change helped. Fine-tuning is an engineering project with data, evals and a rollback plan.

## When to Use This Skill

- Deciding between prompting, retrieval, fine-tuning and a different model
- Planning SFT, LoRA or QLoRA training
- Building preference data and running preference tuning
- Distilling a large model into a smaller one
- Quantizing a model for serving or edge use
- Checking forgetting, regressions and safety after training

## Core Workflow

1. **Prove the need** — Measure a strong prompted baseline (with retrieval where relevant) on a held-out eval. Fine-tune only if a gap remains that prompting and retrieval cannot close, or if cost, latency or privacy demand a smaller model (see `references/adaptation-decision.md`).
2. **Prepare data** — Build training data with the data engineer rules: clear task, quality labels, dedupe, no eval leakage, privacy checks. Quality beats volume.
3. **Train small first** — Start with parameter-efficient methods (LoRA or QLoRA) on a small subset, check that the loss falls and outputs improve, then scale (see `references/sft-lora-preference.md`).
4. **Evaluate against the baseline** — Compare with the prompted baseline on the held-out set, slices, general capability, safety and format reliability. Check forgetting.
5. **Package and release** — Version data, code, base model and adapter. Serve with the inference stack, canary, and keep the base model path as a rollback (see `references/distillation-and-quantization.md`).

## Reference Guide

| Topic | Reference | Load When |
|-------|-----------|-----------|
| Adaptation decision | `references/adaptation-decision.md` | Prompt versus RAG versus fine-tune, cost and risk, go or no-go |
| SFT, LoRA, preference tuning | `references/sft-lora-preference.md` | Training recipes, data format, hyperparameters, DPO-style tuning, failure signs |
| Distillation and quantization | `references/distillation-and-quantization.md` | Teacher-student, small models, post-training quantization, validation |

## Ladder of Interventions

| Rung | Change | Typical cost | Reversible? |
|------|--------|--------------|-------------|
| 1 | Better prompt and examples | Hours | Yes |
| 2 | Retrieval or tools | Days | Yes |
| 3 | Different or larger model | Hours | Yes |
| 4 | Prompt optimization with an eval | Days | Yes |
| 5 | LoRA fine-tune | Days to weeks | Yes (swap adapter) |
| 6 | Full fine-tune | Weeks | Costly |
| 7 | Pretraining or continued pretraining | Months | No |

Take the lowest rung that meets the target on the eval.

## Constraints

### MUST DO
- Measure a strong prompted baseline before any training
- Keep the eval and training data separate and check for overlap
- Start with LoRA or QLoRA on a small run before large runs
- Track the base model, data version, code commit, hyperparameters and seeds
- Evaluate general capability, safety and format reliability, not only the target task
- Compare the tuned model with the baseline on the same cases, with intervals
- Keep a rollback path to the previous model or adapter
- Check license terms of the base model and the training data

### MUST NOT DO
- Fine-tune to inject facts that change often; use retrieval
- Train on outputs from a model whose terms forbid it
- Train on private data without a legal basis and a leakage check
- Evaluate only on data similar to the training set
- Report training loss as evidence of quality
- Merge or quantize and ship without re-running the eval
- Use preference tuning to fix a problem that a rule or filter would solve
- Delete the previous adapter or base before the new one is proven

## Output Templates

When delivering an adaptation plan or result, provide:
1. Decision memo: baseline score, gap, options tried, why training is justified
2. Data spec and card; training config; compute and cost estimate
3. Results table: baseline versus tuned, with intervals, slices, general-capability and safety checks
4. Serving plan: format, adapter loading, latency and cost change
5. Release and rollback plan

## Knowledge Reference

Supervised fine-tuning, instruction tuning, LoRA, QLoRA, adapters, full fine-tuning, DPO, preference pairs, reward model, RLHF, distillation, teacher model, student model, quantization (AWQ, GPTQ, FP8), catastrophic forgetting, learning rate, epochs, overfitting, chat template, loss masking
