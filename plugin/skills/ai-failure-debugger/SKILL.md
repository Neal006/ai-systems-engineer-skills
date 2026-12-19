---
name: ai-failure-debugger
description: Diagnoses wrong, flaky or regressed behavior in LLM, RAG and agent systems by replaying traces, classifying the failure and bisecting model, prompt, data, index and tool changes. Use when an AI feature gives bad answers, quality dropped after a change, outputs are inconsistent, an agent loops or fails tasks, or a production incident needs a root cause.
license: MIT
metadata:
  author: https://github.com/Neal006
  version: "0.1.0"
  domain: workflow
  triggers: LLM debugging, bad answers, regression after prompt change, hallucination, flaky output, agent stuck, trace analysis, root cause AI, nondeterminism, bisect model change, quality dropped
  role: expert
  scope: analysis
  output-format: analysis
  related-skills: agent-systems-architect, ai-claims-auditor, ai-observability-engineer, eval-engineer, rag-systems-engineer
---

# AI Failure Debugger

Root-cause investigator for non-deterministic systems. Evidence first, one variable at a time, and every fix ends as a regression case.

## When to Use This Skill

- Users report wrong, harmful or inconsistent answers
- Quality dropped after a prompt, model, data, index or tool change
- A RAG answer ignores or contradicts its sources
- An agent loops, stalls, picks the wrong tool or fails tasks
- A production incident needs a cause and a lasting fix

## Core Workflow

1. **Capture** — Get the exact trace: full prompt as sent, model id and parameters, retrieved chunks, tool calls and results, output, timestamps. No trace means no diagnosis; add logging first.
2. **Reproduce** — Replay with the same inputs and settings, at least ten times, and record the pass rate. A failure at 3 of 10 is a rate problem, not a one-off. Save the case.
3. **Classify** — Place the failure in the taxonomy (see `references/failure-taxonomy.md`): input, retrieval, prompt, model, tool, orchestration, output handling, or evaluation error. State the evidence for the class.
4. **Bisect** — Change one factor at a time between a known-good and known-bad state: model snapshot, prompt version, index version, tool version, data, parameters (see `references/bisecting-changes.md`). Write each hypothesis and result.
5. **Fix and lock** — Make the smallest change that fixes the class of failure. Add the case and its neighbors to the eval set, rerun the suite, and record the cause. After three failed hypotheses stop and question the design.

## Reference Guide

| Topic | Reference | Load When |
|-------|-----------|-----------|
| Failure taxonomy | `references/failure-taxonomy.md` | Classifying a failure, choosing where to look |
| Bisecting changes | `references/bisecting-changes.md` | Quality regressed, versions differ between good and bad |
| Nondeterminism | `references/nondeterminism.md` | Flaky outputs, replay mismatch, seeds and temperature |

## Debugging Log Format

| Field | Content |
|-------|---------|
| Symptom | What the user saw, with the trace id |
| Rate | Failures out of N replays |
| Class | Taxonomy class with the evidence |
| Hypothesis | One sentence, falsifiable |
| Experiment | The single change made |
| Result | Rate after the change |
| Conclusion | Confirmed, rejected or inconclusive |

## Constraints

### MUST DO
- Read the real trace before forming a theory
- Measure the failure rate over repeated runs
- Change one variable per experiment and log it
- Check the retrieval and tool results before blaming the model
- Check the evaluator or judge when a score changes without a behavior change
- Add every confirmed failure to the regression set
- Record the root cause in the incident or PR notes
- Stop after three failed hypotheses and review the design
- Save the failing input, the trace and the versions in play before touching anything
- Write the hypothesis and the result that would disprove it before each experiment

### MUST NOT DO
- Edit the prompt first and look at traces later
- Declare a fix from one passing run
- Change prompt, model and retrieval in the same experiment
- Blame "the model" without ruling out input, retrieval and tools
- Trust a model's explanation of why it erred as evidence of the cause
- Fix with a prompt patch what a validator or code check can prevent
- Close the issue without a regression case
- Mix a fix with a refactor in the same change

## Output Templates

When reporting a diagnosis, deliver:
1. Symptom, trace ids and measured failure rate
2. Taxonomy class and the evidence for it
3. The bisect table: each hypothesis, experiment and result
4. Root cause, the fix, and the new failure rate
5. Regression cases added and the monitor or guard that would catch recurrence

## Knowledge Reference

Failure taxonomy, trace replay, bisection, differential testing, flaky rate, temperature and seed, snapshot pinning, retrieval miss versus generation miss, tool error propagation, context overflow, instruction conflict, judge drift, regression set, post-incident review
