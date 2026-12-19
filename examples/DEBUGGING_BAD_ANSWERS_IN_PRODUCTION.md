# Debugging Bad Answers in Production

> **Skills used:** AI Observability Engineer (`ai-observability-engineer`), AI Failure Debugger (`ai-failure-debugger`), RAG Systems Engineer (`rag-systems-engineer`), Eval Engineer (`eval-engineer`)
> **Commands used:** `operate:incident`, then `eval:create`
> **Estimated time:** 1-2 hours
> **Difficulty:** Intermediate

## Overview

A support bot told a customer the refund window is 60 days. It is 30. This walkthrough finds the first wrong step from the trace, checks how widespread it is, fixes the cause and turns the failure into a test.

The scenario and the numbers are invented.

---

## Step 1: Capture the trace

**Prompt:**

```text
/operate:incident "Customer was told refunds are allowed within 60 days. Trace id tr_8f21. Policy says 30."
```

**What the skill does:** `ai-failure-debugger` starts from the exact trace and will not theorize without one. The command rates severity on the scale in `plugin/references/severity.md`. A stale answer that 10 of 10 replays reproduce is a serious failure under plausible conditions, so it starts at High. It lists containment steps for you to take and does not change production itself.

---

## Step 2: Find the first wrong step

**What the skill does:** the `trace-analyst` agent reads the trace step by step and tags the first wrong step with the failure taxonomy (input, retrieval, prompt, model, tool, orchestration, output handling, evaluation).

**Output excerpt** (`ai/incidents/I-2026-12-01/analysis.md`):

```text
Step 1  Query rewrite       ok
Step 2  Retrieval           FIRST WRONG STEP: rank 1 is "returns-policy-2024.md" (dated last year); the current page is rank 4
Step 3  Generation          follows rank 1 faithfully; cites it
Class   retrieval / stale source. Contributing: freshness field not used in ranking.
```

The model used what it was given, so this is not a generation error. Changing the prompt would hide the cause and leave the stale page in the index.

---

## Step 3: Measure how widespread it is

**What the skill does:** `ai-failure-debugger` replays the question at least ten times to get a pass rate, then looks for neighbors: other questions whose top result is an old page. `ai-observability-engineer` is the skill to ask when the traces needed to do that are missing.

```text
Replays of the refund question: 10 of 10 return the old page at rank 1.
Neighbors: 14 policy pages have a newer version in the index. 6 of them outrank the current page for common questions.
```

The failure is a class, not a single case.

---

## Step 4: Fix the class and lock it

**Fix candidates** from `rag-systems-engineer`: remove superseded pages from the index, add a recency signal to ranking, and show the page date to the user.

**Lock:** `operate:incident` drafts one regression case for each confirmed failure in `ai/incidents/<id>/regression-cases.jsonl`, with customer data redacted. `/eval:create` then adds them to the eval set for the fix, so the suite fails if the old pages come back.

**Postmortem** (`ai/incidents/<id>/postmortem.md`): blameless, with each claim marked `confirmed` or `hypothesis`. Here, "the current page ranks below the old one" is confirmed by the trace. "Other users saw the wrong answer" stays a hypothesis until the logs are searched.

---

## What to do next

- Run `/build:execute` for the fix, then `/review:run`.
- Ask `ai-observability-engineer` to add an alert on retrieved-page age, so the next stale page is found before a customer finds it.
