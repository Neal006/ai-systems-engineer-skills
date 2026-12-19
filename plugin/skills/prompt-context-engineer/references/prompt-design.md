# Prompt Design

Good prompts are short, specific and tested. Every sentence should change behavior on at least one eval case. If it does not, delete it.

## Principles

| Principle | Practice |
|-----------|----------|
| Say what, for whom, and in what form | Task, audience, output format, length |
| Be explicit about boundaries | What to do when the input is out of scope, ambiguous or missing |
| Give reasons for rules | "Do not guess dates, because downstream billing depends on them" generalizes better than "Never guess" |
| Prefer positive instructions | State the wanted behavior; keep a few "do not" lines for real failure classes |
| Use examples sparingly | Examples teach format and edge cases; too many anchor the model to surface features |
| Put priority in the text | "If rules conflict, rule 1 wins" |
| Keep one job per prompt | Split classification, extraction and writing into steps when each needs its own eval |

## Worked rewrite

Before:

```
You are a helpful AI assistant. Please read the following email and tell me what it is about
and if it is urgent and what category it is. Be accurate!!! {email}
```

After:

```
Classify the support email below.

Return JSON with:
- "category": one of "billing", "bug", "feature_request", "account", "other"
- "urgent": true only if the sender reports data loss, a security issue, or a service outage
- "reason": one sentence quoting the words that decided the category

If the email is empty or not a support request, return {"category": "other", "urgent": false, "reason": "not a support request"}.

<email>
{email}
</email>
```

What changed: output contract, defined terms for "urgent", an out-of-scope path, delimited data, no filler.

## Examples (few-shot)

- Choose 3 to 8 examples that cover distinct cases, including one boundary case and one refusal.
- Match the real input style (typos, length, language).
- Keep example outputs perfectly formatted; models copy flaws.
- Hold eval items out of the examples (see the claims auditor on leakage).
- Rotate or select examples by similarity only if an eval shows a gain; selection adds latency and a retrieval dependency.

## Reasoning

| Need | Approach |
|------|----------|
| Multi-step logic, math, planning | Ask for step-by-step reasoning before the answer, or use a model's built-in reasoning mode |
| Machine-parsed answer | Put reasoning in a separate field or channel; parse only the final field |
| Latency or cost sensitive | Test whether reasoning helps at all; for simple tasks it adds cost without gain |
| Verifiable tasks | Generate, then check with code or a second pass |

Do not show raw model reasoning to end users unless the product needs it; treat it as a debugging aid.

## Tone and role

Roles change style more than skill. Use one when style matters ("write as a support agent for a bank, formal and brief"). Skip generic roles ("world-class expert"); test whether they help.

## Handling uncertainty

- Offer an explicit "unknown" or "needs more information" output.
- For retrieval, state: "Answer only from the sources. If they do not contain the answer, say so."
- Ask for citations as source ids that code can check.

## Model-specific tuning

Different models respond differently to formatting, placement of instructions and examples. Keep the prompt provider-neutral where possible and place model-specific changes in a small override section. Re-run the eval after each model change; check the provider's current prompting guide for guidance on your target model.

## Iteration loop

1. Run the eval; collect failures.
2. Cluster failures by cause (ambiguity, missing rule, format, capability).
3. Pick the largest cluster; choose the smallest change that targets it.
4. Run again; compare with the paired interval.
5. Keep the change only if it helps beyond noise and does not harm other slices.
6. Record the version, the change and the numbers.

## Common defects

| Defect | Symptom | Fix |
|--------|---------|-----|
| Vague criterion | Inconsistent labels | Define the term with examples of each side |
| Contradictory rules | Random behavior | Remove or rank the rules |
| Overlong prompt | Ignored middle rules, high cost | Cut; move rules to code; split steps |
| Example overfit | Copies example wording | Diversify; reduce count |
| Unmarked data | Injection and confusion | Delimit and label |
| Hidden dependency | Works only with a certain date or user field | Make inputs explicit |
