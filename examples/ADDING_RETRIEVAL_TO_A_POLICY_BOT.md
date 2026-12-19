# Adding Retrieval to a Policy Bot

> **Skills used:** AI Feature Scoper (`ai-feature-scoper`), AI Systems Architect (`ai-systems-architect`), Eval Engineer (`eval-engineer`), RAG Systems Engineer (`rag-systems-engineer`)
> **Commands used:** `scope:create`, `design:create`, `eval:create`, `build:execute`
> **Estimated time:** 1-2 days
> **Difficulty:** Intermediate

## Overview

An HR policy assistant answers from a prompt that has the policy text pasted in. The policy set has grown to 600 pages, so the prompt no longer fits and answers have got worse. This walkthrough scopes the problem, picks the simplest design that can fix it, writes the eval first, and builds retrieval only after a baseline exists.

The scenario and the numbers are invented.

---

## Step 1: Scope the change with AI Feature Scoper

**Command:**

```text
/scope:create "HR policy assistant gives 'not covered' answers for policies that exist. Fix it."
```

**What the skill does:** `ai-feature-scoper` asks one question at a time (who asks, what an error costs, who is accountable) and writes the task as input to output with ten real examples. It insists on a non-AI baseline and on a metric with a threshold before any design.

**Output excerpt** (`ai/changes/C-001/brief.md`):

```text
Task      Answer an employee's policy question from the current HR policy set, or say it is not covered.
Baseline  Keyword search over the policy pages, top result shown to the employee. Not yet measured.
Metric    Correct answer rate on 200 real questions. Target 80%. Guardrail: unsupported answers under 3%.
Risk tier T2 (employees may act on the answer; HR reviews complaints)
Decision  Go. Spike: retrieval over 40 pages, 30 questions, pass line 70%.
```

The brief ends in a decision for you. In an unattended run the command stops with `BLOCKED:` here, because approving a brief is your call.

---

## Step 2: Choose the simplest pattern with AI Systems Architect

**Command:**

```text
/design:create C-001
```

**What the skill does:** `ai-systems-architect` starts at the lowest rung of the pattern ladder and climbs only when measured failures say the rung below cannot do the job.

**Output excerpt** (`ai/changes/C-001/design.md`):

```text
Rung 1 (single prompt) scores 72.5% on 200 questions. 62% of misses say "not covered" for policies that exist.
The cause is missing context, not weak reasoning. That points to rung 4 (retrieval). Rungs 5 to 7 do not add context.
Failure modes: stale page ranks first; answer not supported by sources; page the user may not see.
Controls: freshness field in ranking; citations required, abstain when none match; permission filter before ranking.
Change class C2. Rollout: shadow, then 10% canary, then full. Rollback: previous prompt.
```

---

## Step 3: Write the eval first with Eval Engineer

**Command:**

```text
/eval:create C-001
```

**What the skill does:** `eval-engineer` writes the cases, the graders and the gates, then runs the current system to record a baseline. It sizes the test with the script:

```bash
python3 plugin/runtime/aisecheck.py sample-size --baseline 0.725 --delta 0.05
```

```text
baseline 0.725 -> target 0.775 (alpha 0.05, power 0.8)
cases per system, independent samples: 1177
cases for a 95% interval half-width of 0.05: 307
Independent two-proportion estimate. Comparing both systems on the same cases (paired) usually needs fewer. Slices need their own sample.
```

The eval plan records the gap: 200 cases are available, which is enough to see a large gain and not a small one, so results are reported with intervals and small slices are marked indicative.

---

## Step 4: Build retrieval with RAG Systems Engineer

**Command:**

```text
/build:execute C-001
```

**What the skill does:** `rag-systems-engineer` builds ingestion, hybrid search, reranking and grounded generation as one small change. After each iteration, `build:execute` compares the candidate with the baseline on the same cases:

```bash
python3 plugin/runtime/aisecheck.py compare results/baseline.jsonl results/candidate-1.jsonl --metric correct
```

```text
metric correct: n=200 baseline=0.7250 candidate=0.8400
diff +0.1150  95% CI [+0.0600, +0.1750]  (10000 resamples, seed 0)
verdict: improved  non_inferior(margin 0.0): True
```

The interval does not include zero, so the gain is larger than noise. The guardrail metric is checked the same way. Grounded answers rose from 88% to 97.5%, with an interval of +4.5 to +14.5 points.

**Build log** (`ai/changes/C-001/build/log.md`) keeps one line for each iteration: what changed, the verdict, cost and latency against budget. The command never commits. It proposes a message whose only trailer is `Change: C-001`.

---

## What to do next

- `/review:run C-001` for the checks and graders, and `/review:redteam C-001 <test-target>` because the change adds retrieval of text the system does not control.
- `/ship:check C-001` to fill the readiness review.
