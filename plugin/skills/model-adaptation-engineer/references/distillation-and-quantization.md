# Distillation and Quantization

Both shrink the cost of a model. Distillation moves a skill into a smaller model. Quantization stores the same model with fewer bits. Both need evals before and after.

## Distillation

A **teacher** (large, strong) produces outputs. A **student** (smaller) is trained on them.

### Pipeline

```text
task prompts -> teacher outputs -> filter/verify -> student SFT data -> train student -> eval vs teacher and vs baseline
```

| Step | Practice |
|------|----------|
| Prompts | Use real production-like inputs with good coverage; stratify by slice |
| Teacher outputs | Use the best teacher setup (prompt, retrieval, reasoning); record version |
| Filter | Verify with code checks, tests, a judge calibrated on human labels, or consensus of several samples |
| Format | Match the student's chat template; keep answer formats strict |
| Train | LoRA or full fine-tune of the student; 1 to 3 epochs |
| Evaluate | On a held-out real set labeled by humans, not by the teacher |
| Compare | Student versus teacher versus the student's own prompted baseline; cost and latency |

### Variants

| Variant | Description |
|---------|-------------|
| Output distillation | Student imitates teacher text |
| Reasoning distillation | Student learns teacher's reasoning traces; check that traces are correct and permitted |
| Logit distillation | Student matches teacher probability distributions; needs access to logits and the same tokenizer family in practice |
| Task-specific classifier | Train a small classifier from teacher labels for routing, moderation or tagging; often the best value |

### Cautions

- The student rarely beats the teacher. Set the target as "within X points of the teacher on our eval at Y% of the cost".
- Teacher errors become student errors; verify labels.
- Check the teacher model's terms of use before using its outputs for training.
- Evaluate on human-labeled data; teacher-labeled eval data rewards imitation of the teacher's mistakes.
- Keep the teacher as the fallback for low-confidence cases (cascade): the student answers, and uncertain cases go to the teacher.

### Cascade pattern

```python
def answer(req):
    out = student.generate(req)
    if out.confidence >= 0.85 and passes_checks(out):
        return out
    return teacher.generate(req)      # fallback; measure the fallback rate
```

Confidence must be validated: check that the confidence score separates correct from incorrect answers on the eval set (calibration plot or AUROC).

## Quantization

Quantization stores weights (and sometimes activations or KV cache) in fewer bits.

| Format | Typical use | Notes |
|--------|-------------|-------|
| BF16 or FP16 | Baseline | Reference quality |
| FP8 | Recent GPUs, serving | Small quality change in many cases; hardware support needed |
| INT8 | Broad hardware | Often safe for many models |
| 4-bit (AWQ, GPTQ and others) | Memory-limited serving, edge | Larger risk; test hard slices |
| GGUF formats | llama.cpp style runtimes | Many quantization levels; pick by eval |
| Quantization-aware training | When post-training quantization loses too much | More effort |

Post-training quantization usually needs a small calibration set. Use samples that look like production inputs, not generic text, so scales match your data.

### Validation protocol

1. Run the full task eval on the unquantized model; record scores.
2. Quantize with the chosen method and calibration data.
3. Run the same eval; compute paired differences with intervals.
4. Check slices: long context, code, math, rare languages, structured output, safety.
5. Check serving metrics: memory, TTFT, TPOT, throughput, cost per million tokens.
6. Accept only if quality loss is within the agreed margin and the gain in cost or latency is real.

Record the result in a table:

| Variant | Eval score (95% CI) | Format valid | p95 TTFT | Tokens/s | GPU memory | Cost per M tokens |
|---------|--------------------|--------------|----------|----------|------------|-------------------|
| BF16 | | | | | | |
| FP8 | | | | | | |
| 4-bit | | | | | | |

### Common problems

| Symptom | Cause | Action |
|---------|-------|--------|
| Quality drop on one slice only | Calibration data lacks that slice | Recalibrate with a mixed set |
| Broken JSON or tool calls | Sensitive formatting tokens | Test structured output; try a higher precision |
| Speed gain missing | No kernel support for the format on the GPU | Check engine and hardware; try another format |
| Perplexity fine but task worse | Perplexity is not the task metric | Judge by the task eval |

## Pruning and other compression

Pruning, layer dropping and low-rank factorization can shrink models, but need more effort and retraining, and often give less benefit than choosing a smaller model and fine-tuning it. Try them only when quantization and distillation are not enough.

## Merging and adapters

- Adapters can be loaded per request on a shared base model, so one deployment serves many variants.
- Merging an adapter into the base removes load-time cost but loses easy switching.
- Weight-merging methods (averaging several tuned models) can combine skills; always run the full eval on the merged model.

## Release checklist

- [ ] Student or quantized model evaluated on the held-out human-labeled set
- [ ] Compared with baseline and teacher; intervals reported
- [ ] Safety, format and slice checks pass
- [ ] Serving metrics measured on target hardware
- [ ] Rollback path kept (previous model or adapter)
- [ ] Terms of use for teacher and data reviewed and recorded
