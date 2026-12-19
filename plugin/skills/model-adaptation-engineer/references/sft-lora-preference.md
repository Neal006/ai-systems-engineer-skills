# SFT, LoRA and Preference Tuning

Library names, flags and defaults change often. Use the recipes below as structure and check the current docs of the training library you use (for example Hugging Face Transformers, PEFT and TRL).

## Supervised fine-tuning (SFT)

SFT trains the model to produce the target output for each input. Data rows are chat-formatted examples.

```json
{"messages": [
  {"role": "system", "content": "You extract invoice fields as JSON."},
  {"role": "user", "content": "Invoice text: ..."},
  {"role": "assistant", "content": "{\"vendor\": \"Acme\", \"total\": \"42.00\", \"currency\": \"USD\"}"}
]}
```

### Data rules

| Rule | Reason |
|------|--------|
| Use the model's exact chat template at train and serve time | Template mismatch is a common silent failure |
| Train loss only on assistant tokens | Avoid learning to copy prompts |
| Consistent format and style across rows | The model learns the pattern you show |
| Include hard and negative cases (missing fields, refuse, ask a question) | Avoids overconfident behavior |
| Remove duplicates and contradictory rows | Contradictions teach noise |
| Keep length distribution close to production | Avoid length bias |
| Hold out an eval set that no row resembles | Honest results |
| Add some general-instruction data (5 to 20%) when forgetting is a risk | Retains general ability |

Size guidance: format and style tasks often work with a few hundred to a few thousand clean examples; skill tasks need more. Measure the learning curve: train on 25%, 50%, 100% and plot eval score. If the curve is flat, more data of the same kind will not help.

## LoRA and QLoRA

LoRA freezes the base weights and trains small low-rank matrices added to chosen layers. It uses much less memory, trains faster, and produces a small adapter file you can swap. QLoRA does the same on a base model loaded in 4-bit, which fits larger models on a single GPU.

```python
# Structure only; check current library APIs before use.
from peft import LoraConfig
from trl import SFTConfig, SFTTrainer

lora = LoraConfig(
    r=16, lora_alpha=32, lora_dropout=0.05,
    target_modules="all-linear", task_type="CAUSAL_LM",
)
args = SFTConfig(
    output_dir="out/invoice-v1",
    learning_rate=2e-4,           # LoRA tolerates higher rates than full fine-tuning
    num_train_epochs=2,
    per_device_train_batch_size=4,
    gradient_accumulation_steps=8,
    warmup_ratio=0.03,
    lr_scheduler_type="cosine",
    bf16=True,
    logging_steps=10,
    eval_strategy="steps", eval_steps=100,
    seed=42,
)
trainer = SFTTrainer(model=model, args=args, train_dataset=train_ds,
                     eval_dataset=dev_ds, peft_config=lora)
trainer.train()
```

### Starting hyperparameters (then tune with evals)

| Parameter | Typical start | Notes |
|-----------|---------------|-------|
| Rank r | 8 to 32 | Higher rank for harder tasks; diminishing returns |
| Alpha | 1 to 2 times r | Scales the update |
| Learning rate | 1e-4 to 2e-4 (LoRA) | Lower for full fine-tuning (1e-5 to 5e-5) |
| Epochs | 1 to 3 | More epochs overfit small data |
| Effective batch size | 16 to 64 | Use gradient accumulation |
| Max sequence length | Cover 99% of rows | Truncation silently cuts answers |

### Monitor

- Training and dev loss: dev loss rising while train loss falls means overfitting.
- Sample generations at each checkpoint on a fixed set of prompts.
- Task metric on the dev set every few hundred steps.
- Pick the checkpoint by the task metric, not by loss.

## Preference tuning

Preference methods train on pairs: a chosen and a rejected answer for the same prompt.

| Method | Idea | Notes |
|--------|------|-------|
| DPO and variants | Directly optimize the model to prefer chosen over rejected, with a reference model | Simple; sensitive to data quality and beta |
| Reward model plus RL | Train a scorer, then optimize the policy against it | Complex; reward hacking risk |
| Rejection sampling fine-tuning | Sample many answers, keep the best by a scorer, then SFT | Easy and robust |

Data for pairs: human preferences, model-ranked pairs checked by humans, or pairs from on-policy samples (from the model being tuned). Make the chosen answer better in a single clear way; noisy pairs teach noise.

Risks: length inflation (longer answers preferred), sycophancy, loss of diversity, reward hacking. Control with length-normalized evaluation, a held-out human rubric, and a safety eval.

Use preference tuning for tone, helpfulness or a known bad habit after SFT gives a good base. Use rules, filters or retrieval for problems they can solve more cheaply.

## Full fine-tuning

Updates all weights. Needs far more memory (weights, gradients and optimizer states), risks forgetting, and produces a full model copy. Use it only when LoRA measured results are not enough.

## Forgetting and regressions

After training, run:

| Check | Method |
|-------|--------|
| General ability | A small suite of general tasks (instruction following, reasoning, code) compared with the base |
| Safety | Refusal and harm tests; over-refusal tests |
| Format | Schema validity rate |
| Languages and slices | Slices that were rare in training |
| Long context | If the use case needs it |
| Calibration | Does it say "I do not know" when the answer is missing? |

If general ability drops, mix in general data, lower the learning rate or rank, train fewer epochs, or merge adapter weights with a scale below 1.

## Reproducibility record

| Item | Record |
|------|--------|
| Base model | Exact name, revision hash, license |
| Data | Version, checksum, filters |
| Code | Commit, library versions |
| Config | All hyperparameters, seed, hardware |
| Artifacts | Adapter files, tokenizer, chat template, merged model hash |
| Results | Eval run ids with intervals |

## Failure signs

| Symptom | Likely cause |
|---------|--------------|
| Outputs repeat or never stop | Wrong end-of-sequence token or template |
| Great loss, poor outputs | Overfit, leakage in dev set, or template mismatch |
| Worse than prompted baseline | Data noise, too little data, wrong task framing |
| Copies prompt text | Loss on prompt tokens |
| Refuses everything or nothing | Safety behavior shifted; check data and run safety eval |
| Only works on training-like inputs | Narrow data; add variety |
