# Shipping a Prompt Change

> **Skills used:** Prompt Context Engineer (`prompt-context-engineer`), AI Claims Auditor (`ai-claims-auditor`), Eval Engineer (`eval-engineer`), AI Release Engineer (`ai-release-engineer`)
> **Commands used:** `build:execute`, `review:run`, `ship:check`
> **Estimated time:** 1-2 hours
> **Difficulty:** Beginner

## Overview

A teammate rewrote the system prompt of a ticket classifier and says it is "clearly better". This walkthrough shows how to turn that claim into evidence, what "inconclusive" means, and how to release a prompt like code.

The scenario and the numbers are invented. The `aisecheck.py` output is real output from synthetic files.

---

## Step 1: Treat the prompt as code

**Prompt:**

```text
We changed the classifier prompt. Set it up so we can compare it with the old one and roll back.
```

**What the skill does:** `prompt-context-engineer` stores the prompt as a file with an id, an owner and an eval result, and logs the exact prompt sent. `aisecheck.py check` also flags problems that code can decide, such as a model call with no timeout, no output limit and an unpinned model id:

```text
error   eval-artifacts   .  model calls found but no eval files (expected a path like evals/ or eval_*.py)
warning llm-call-bounds  app/bot.py:7  model call has no output token limit (max_tokens or similar)
warning llm-call-bounds  app/bot.py:7  model call has no timeout (and none found on the client)
warning model-pins       app/bot.py:7  model id 'gpt-4o' has no date or version; confirm it is a fixed snapshot
```

---

## Step 2: Compare on the same cases

**Command:**

```text
/build:execute C-004
```

The new prompt and the old one run on the same 300 cases, with the same model, settings and judge.

```bash
python3 plugin/runtime/aisecheck.py compare results/baseline.jsonl results/candidate-1.jsonl --metric correct
```

```text
metric correct: n=300 baseline=0.7367 candidate=0.7767
diff +0.0400  95% CI [+0.0000, +0.0800]  (10000 resamples, seed 0)
verdict: inconclusive  non_inferior(margin 0.0): False
```

The candidate scores 4 points higher, but the interval starts at zero. With 300 cases the data cannot tell a 4-point gain from no gain. The right words are "inconclusive", not "better".

---

## Step 3: Audit the claim

**Prompt:**

```text
The author says the new prompt is clearly better: +4 points on 300 cases. Audit that claim.
```

**What the skill does:** `ai-claims-auditor` restates the claim in measurable terms, then checks the comparison, the evidence and the transfer to production. It ends with a verdict and the cheapest check that would settle it.

```text
Verdict   Partly supported: the direction is positive; the size is not established.
Findings  1. Interval includes zero (+0.0 to +8.0 points).
          2. The 300 cases were also used while editing the prompt, so +4 is an upper bound.
          3. No slice results; the gain may sit in one ticket type.
Cheapest  Score a fresh 300 cases that no one has seen. Sample size for 71% to 76% is 1,222 cases per system.
Safe      "On 300 cases the new prompt scored 4 points higher; the gain is not yet distinguishable from noise."
```

---

## Step 4: Gate, review and release

**Command:**

```text
/review:run C-004
```

The review reads `evals/gates.yaml`. If the gate says a change must beat the baseline with the interval above zero, this change does not pass, and the report says why. If the owner accepts a "not worse" gate instead, the command checks non-inferiority with a margin:

```bash
python3 plugin/runtime/aisecheck.py compare results/baseline.jsonl results/candidate-1.jsonl --metric correct --margin 0.02
```

```text
verdict: inconclusive  non_inferior(margin 0.02): True
```

Then `/ship:check C-004` fills the readiness review: the prompt version, the previous version kept for rollback, the rollout stages (shadow, canary, full) and the rollback trigger. `ai-release-engineer` owns those rows. Nothing is deployed by the command.

---

## What to do next

- Add the fresh 300 cases to the eval set so the next prompt change starts from a bigger sample.
- Ask `eval-engineer` for a regression suite that runs in CI on every prompt change.
