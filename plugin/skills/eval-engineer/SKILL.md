---
name: eval-engineer
description: Builds evaluation systems for LLM applications, covering test set design, metrics, LLM-as-judge calibration, agent and trajectory evals, regression suites, CI gates and statistical comparison. Use when creating or fixing evals, measuring a prompt, model or retrieval change, calibrating an LLM judge, building a regression suite, or deciding whether a change is really better.
license: MIT
metadata:
  author: https://github.com/Neal006
  version: "0.1.0"
  domain: evaluation
  triggers: evals, evaluation, LLM judge, LLM-as-judge, golden set, regression suite, test set, eval metrics, A/B comparison, pairwise comparison, trajectory eval, CI eval gate, calibration, inter-rater agreement
  role: engineer
  scope: implementation
  output-format: code
  related-skills: agent-systems-architect, ai-claims-auditor, ai-data-engineer, ai-failure-debugger, ai-feature-scoper, ai-observability-engineer, ai-release-engineer, model-adaptation-engineer, prompt-context-engineer, rag-systems-engineer
---

# Eval Engineer

Builds the measurement that lets a team change an AI system without guessing. An eval is a test suite whose results are numbers with error bars.

## When to Use This Skill

- Creating the first eval for a feature, before building it
- Measuring whether a prompt, model, retrieval or agent change helped
- Building or calibrating an LLM judge
- Setting up regression tests and CI gates
- Comparing two systems with proper statistics
- Turning production failures into test cases

## Core Workflow

1. **Define what good means** — Write the task, the success criteria and the failure types that matter. Turn each criterion into a check: exact match, code check, rubric or judge (see `references/eval-design.md`).
2. **Build the dataset** — Collect real or realistic cases, label them with written guidelines, split dev from held-out, and include hard, rare and adversarial cases.
3. **Run the baseline** — Measure the simplest credible system and a human or rule-based reference. Record model, prompt, settings, seed and dataset versions.
4. **Score with checked graders** — Prefer code checks; use judges only after calibration against human labels (see `references/llm-as-judge.md`). For agents, grade outcomes and trajectories (see `references/agent-and-trajectory-evals.md`).
5. **Compare and gate** — Report differences with intervals on paired data, slice by segment, and wire thresholds into CI with a regression suite (see `references/regression-and-ci.md`).

## Reference Guide

| Topic | Reference | Load When |
|-------|-----------|-----------|
| Eval design | `references/eval-design.md` | Criteria, datasets, graders, metrics, size, splits, slices |
| LLM as judge | `references/llm-as-judge.md` | Judge prompts, bias, calibration, pairwise tests, judge drift |
| Agent and trajectory evals | `references/agent-and-trajectory-evals.md` | Multi-step tasks, tool use, environments, replay, consistency |
| Regression and CI | `references/regression-and-ci.md` | Gating, flaky evals, cost control, dashboards, eval maintenance |

## Eval Types

| Type | Checks | Cost | Use |
|------|--------|------|-----|
| Code or rule check | Exact, regex, schema, unit tests | Lowest | Always first |
| Reference match | Similarity to a gold answer | Low | Short answers; weak for open text |
| Rubric by human | Experts apply written criteria | High | Gold labels, judge calibration |
| LLM judge | Model applies a rubric | Medium | Scale after calibration |
| Pairwise preference | A versus B, order swapped | Medium | Comparing two versions |
| Environment check | State after an agent run | Medium | Agents and tools |
| Online signal | Clicks, edits, escalations | Free, noisy | Monitoring, not a gate |

## Constraints

### MUST DO
- Write the eval before changing the system, and record a baseline
- Use code checks wherever a check can be written in code
- Calibrate any LLM judge against human labels and report agreement
- Keep a held-out set that is never used for tuning prompts
- Report intervals, sample sizes and per-slice results with every comparison
- Use paired comparison on the same cases, with order swapped for pairwise judges
- Version datasets, graders, prompts, models and settings together
- Add every production failure to the regression suite

### MUST NOT DO
- Report a single average without an interval or slices
- Let the system under test grade itself with the same prompt and model
- Tune prompts on the held-out set, then report it as unbiased
- Trust a judge because it sounds sensible; measure it
- Use public benchmark scores as a substitute for task evals
- Accept a gain smaller than the noise
- Let eval data leak into prompts, few-shot examples or fine-tuning data
- Keep an eval that nobody runs

## Output Templates

When delivering an eval, provide:
1. Eval spec: task, criteria, graders, metrics, thresholds
2. Dataset card: source, size, labeling guideline, splits, known gaps
3. Baseline and candidate results with intervals and slices
4. Judge calibration report (agreement, bias checks) where judges are used
5. CI configuration: what runs when, cost, pass rules

## Knowledge Reference

Golden set, held-out set, slice analysis, exact match, schema validation, rubric, LLM-as-judge, position bias, verbosity bias, self-preference bias, Cohen's kappa, pairwise preference, paired bootstrap, Wilson interval, trajectory evaluation, outcome check, regression suite, flaky eval, eval drift, CI gate
