# Adaptation Decision

Most problems blamed on "the model does not know our domain" are prompt, retrieval or evaluation problems. Decide with data.

## What each lever changes

| Lever | Changes | Good for | Poor for |
|-------|---------|----------|----------|
| Prompting and examples | Instructions and context at runtime | Format, tone, rules, a few examples | Large knowledge, strict consistency at low cost |
| Retrieval | Facts available at runtime | Changing or private knowledge, citations | Skills and style the model lacks |
| Tools | Actions and exact computation | Math, lookups, side effects | Pure language skill |
| Fine-tuning (SFT) | Behavior, format, style, narrow skill | Consistent output format, domain phrasing, small-model quality, shorter prompts | New facts that change; broad reasoning gains |
| Preference tuning | Which outputs are preferred | Tone, helpfulness, safety trade-offs, reducing a known bad habit | Teaching new knowledge |
| Distillation | Moves a skill into a smaller model | Cost and latency at volume | Tasks the teacher fails |
| Larger or newer base model | General capability | Hard reasoning | Cost-sensitive paths |

## Go or no-go checklist

Answer in order; stop at the first "no".

1. **Is there an eval?** A held-out set with a metric tied to the job. No eval, no tuning.
2. **Is the baseline strong?** Best prompt, a few good examples, retrieval and tools where relevant, and a frontier model, all tried. Record scores.
3. **Is there a gap?** The best baseline misses the target by a margin larger than the noise.
4. **Is the gap about behavior or skill, not facts?** If facts, fix retrieval.
5. **Is there enough quality data?** Typically hundreds to a few thousand good examples for narrow SFT; fewer can work for format learning. Data you can legally use.
6. **Will the gain pay for the work?** Compare: engineering time, training cost, serving changes, maintenance (retrain on each base model update) against savings or value.
7. **Is rollback easy?** Keep the base path and version adapters.

## Typical good reasons

| Reason | Example |
|--------|---------|
| Cost at volume | A fine-tuned small model matches a large prompted model on a narrow task at a fraction of the price |
| Latency | A small model meets a response limit the large one cannot |
| Format reliability | A strict output format fails 5% of the time with prompting and under 0.5% after tuning |
| Prompt size | Tuning replaces a long instruction block, saving tokens on every call |
| Privacy or offline use | Must run on your own hardware |
| Consistent style | Brand voice across thousands of outputs |

## Typical bad reasons

- "We want the model to know our documents" (use retrieval).
- "We heard fine-tuning is better" (measure).
- No eval exists, and tuning is meant to "improve quality".
- The prompt was never iterated against an eval.
- Training data is the output of the same model you are trying to improve, with no new signal.

## Prompt optimization before training

Try a systematic prompt search first: write variants, run the eval, keep the winner; add few-shot examples chosen by retrieval; split a task into steps. Automated prompt optimizers exist, but the eval guards against overfitting to the dev set; confirm gains on the held-out set.

## Cost estimate template

| Item | Estimate |
|------|----------|
| Data preparation (labeling, cleaning) | people-days and vendor cost |
| Training compute | GPU-hours times price, times 2 to 3 for experiments |
| Evaluation | judge calls plus human review |
| Serving change | new hardware, adapter loading, engine support |
| Maintenance | retraining on new base models, data refresh, regression runs |
| Break-even | Savings per month divided by one-time plus monthly cost |

Include the cost of being wrong: if the tuned model underperforms on a slice, what is the harm?

## Decision memo template

```markdown
# Adaptation decision: <task>
## Target
<metric and threshold; source of the number>
## Baselines measured (held-out, n=...)
| System | Score (95% CI) | Cost per 1k requests | p95 latency |
## Gap analysis
<failure types, with counts; which ones tuning can fix>
## Options considered
<prompt, retrieval, bigger model, LoRA, ...>
## Decision
<go / no-go, with the main reason>
## Risks and rollback
```

## Safety and policy checks

- Fine-tuning can weaken safety behavior learned by the base model. Run the safety eval on the tuned model.
- Check that the tuned model does not reproduce private training data (membership and extraction tests on a sample).
- Confirm the license permits fine-tuning and your intended use, and document it.
