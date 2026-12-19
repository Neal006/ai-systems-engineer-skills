---
name: ai-release-engineer
description: Ships AI systems safely, covering versioning of prompts, models, indexes and datasets, CI gates with evals, shadow and canary rollouts, feature flags, A/B tests, rollback and release readiness reviews. Use when releasing a prompt, model, retrieval or agent change, setting up CI for an AI feature, planning a canary or shadow test, defining rollback triggers, or preparing a launch readiness review.
license: MIT
metadata:
  author: https://github.com/Neal006
  version: "0.1.0"
  domain: platform
  triggers: release, deployment, canary, shadow mode, feature flag, rollback, A/B test, CI for LLM, prompt versioning, model registry, launch readiness, model upgrade, staged rollout, MLOps
  role: engineer
  scope: implementation
  output-format: code
  related-skills: ai-observability-engineer, ai-systems-architect, eval-engineer, guardrails-governance-engineer, inference-serving-engineer, llm-gateway-engineer, model-adaptation-engineer
---

# AI Release Engineer

Moves AI changes from a branch to users with evidence, limits and a way back. In AI systems a prompt edit, a model update or a reindex is a release.

## When to Use This Skill

- Releasing a prompt, model, retrieval, tool or agent change
- Setting up CI that runs evals and blocks regressions
- Planning shadow, canary or A/B rollout
- Defining rollback triggers and drills
- Handling provider model deprecations and upgrades
- Running a launch readiness review

## Core Workflow

1. **Version everything that changes behavior** — Prompts, model ids, settings, tool schemas, indexes, embedding models, datasets, judges and guardrail rules get versions and live in source control or a registry (see `references/versioning-artifacts.md`).
2. **Gate with CI** — On each change run unit checks, a smoke eval, then the standard eval; compare candidate to baseline with intervals; block on guardrail or regression failures (see `references/ci-gates.md`).
3. **Roll out in stages** — Offline eval, shadow traffic, canary by percentage or cohort, then full release, each with entry and exit criteria (see `references/rollout-strategies.md`).
4. **Watch and decide** — Monitor quality, safety, cost and latency against pre-set triggers; roll back automatically for hard triggers and by review for soft ones.
5. **Close the loop** — Record the release, add new failures to the regression suite, retire old versions after the rollback window, and update the system card.

## Reference Guide

| Topic | Reference | Load When |
|-------|-----------|-----------|
| Versioning artifacts | `references/versioning-artifacts.md` | Prompt, model, index and dataset versions; registries; pinning; lineage |
| Rollout strategies | `references/rollout-strategies.md` | Shadow, canary, A/B, flags, rollback, provider deprecations |
| CI gates | `references/ci-gates.md` | Pipelines, eval gates, cost, readiness checklists, change classes |

## Change Classes

| Class | Examples | Minimum path |
|-------|----------|--------------|
| C0 | Typo in docs, logging change | Normal code review |
| C1 | Prompt wording edit, threshold tweak | Smoke eval, standard eval before merge |
| C2 | Model version change, retrieval or index change, tool schema change | Standard eval, shadow, canary |
| C3 | New model family, new tool with write access, new data source | Full eval, safety suite, shadow, slow canary, readiness review |
| C4 | New high-risk use case or autonomy level | Governance approval plus C3 path |

## Constraints

### MUST DO
- Treat prompt, model, index and rubric changes as code changes with review
- Pin model versions with dated ids; never rely on a moving alias in production
- Run evals on every change that can alter behavior, with the baseline in the same run
- Define rollback triggers before the rollout starts
- Keep the previous version deployable until the rollback window ends
- Record a release note: what changed, evidence, risks, owner
- Roll out gradually with monitoring on quality, safety, cost and latency
- Test rollback in a drill before it is needed
- Tag every trace and metric with the release version so a regression can be traced to it
- Name an owner who can roll back at any hour during the rollout

### MUST NOT DO
- Edit a prompt in production without a version and a review
- Upgrade a model because a vendor announced it, without an eval
- Release on a gain smaller than the noise
- Ship a change that fails a guardrail metric "because it improves the average"
- Roll out to all users at once for a C2 or higher change
- Delete old index or model versions before the rollback window ends
- Let an A/B test run with no stopping rule
- Skip the readiness review for a new write-capable tool
- Change the eval set and the system in the same release without saying so

## Output Templates

When delivering a release plan, provide:
1. Change summary and class, with the version table (old and new)
2. Eval evidence: baseline versus candidate, intervals, slices, guardrails
3. Rollout plan: stages, traffic share, duration, entry and exit criteria
4. Rollback plan: triggers, owner, steps, tested date
5. Monitoring plan and the release note

## Knowledge Reference

Prompt registry, model registry, semantic versioning, feature flag, shadow deployment, canary release, blue-green, A/B test, sequential testing, rollback trigger, model deprecation, dated model id, lineage, release note, readiness review, change class, CI gate
