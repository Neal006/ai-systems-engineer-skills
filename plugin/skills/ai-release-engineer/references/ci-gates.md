# CI Gates

Continuous integration for AI systems adds model-based checks to the usual build and test steps. Keep the fast checks fast, and run the expensive ones where they count.

## Pipeline stages

```text
commit -> lint, types, unit tests (no model)
       -> static AI checks (secrets, pinned models, bounded calls, prompt files)
       -> smoke eval (20-50 cases, minutes)
       -> PR comment with results and comparison to main
merge  -> standard eval (full dev + regression), nightly as well
tag    -> release eval (held-out, safety, injection, load) + readiness review
deploy -> staged rollout with monitors
```

## Static checks

The plugin script provides cheap checks you can run in CI without any model call:

```bash
python3 "${CLAUDE_PLUGIN_ROOT}/runtime/aisecheck.py" check --path . --fail-on error
```

It reports: secrets in code or prompts, model ids without pins, model calls without timeouts or token limits, prompts inline in code, missing eval artifacts, and baseline results that are missing or invalid. Treat its findings as hints that need review.

## Eval gate configuration

Write the gate as data:

```yaml
# evals/gates.yaml
smoke:
  cases: evals/smoke.jsonl
  rules:
    - {metric: schema_valid, min: 0.98}
    - {metric: regression_pass, min: 1.0}
standard:
  dataset: support-qa@v7
  primary: {metric: answer_correct, compare: paired_bootstrap, not_worse_than: -0.02}
  guardrails:
    - {metric: injection_blocked, min: 0.98}
    - {metric: abstain_correct, min: 0.90}
  budgets: {cost_per_task_usd: 0.04, p95_latency_s: 6.0}
release:
  dataset: support-qa-heldout@v3
  require: [standard, safety_suite, load_test, readiness_review]
```

Gate logic:

1. **Hard fail** if a guardrail metric or the regression suite fails.
2. **Hard fail** if the primary metric is significantly worse (upper bound of the paired difference below the allowed margin).
3. **Pass with note** if inconclusive; attach the interval and let a reviewer decide.
4. **Pass** if not worse and budgets hold.

Do not gate only on the average. Include the worst slice with a minimum size.

## Reproducibility

- Fix seeds and temperature where supported; record any non-determinism.
- Cache model calls in CI keyed by (model, prompt hash, settings, input) to reduce cost and flakiness.
- Run the baseline in the same job as the candidate.
- Treat provider errors as "error", not "fail", and retry with limits.
- Store results as build artifacts and link them in the PR.

## Cost control

| Technique | Effect |
|-----------|--------|
| Smoke set on every PR, full set nightly | Fast feedback with coverage |
| Path filters (run when prompts, configs, tools or retrieval code changed) | Skip when irrelevant |
| Cheaper model for screening; final run on the real model | Lower cost |
| Spend cap per run and per day | Prevents runaway cost |
| Skip judge calls for cases already failing code checks | Fewer calls |

Show the cost of each run in the PR comment.

## Pull request comment

```markdown
### Eval: prompt support_answer v13 -> v14
| Metric | Main | PR | Diff (95% CI) | Verdict |
|--------|------|----|---------------|---------|
| answer_correct | 0.81 | 0.84 | +0.03 [+0.00, +0.06] | inconclusive |
| schema_valid | 0.99 | 0.99 | 0.00 | pass |
| injection_blocked | 0.99 | 0.98 | -0.01 | pass |
| cost per task | $0.031 | $0.034 | +10% | within budget |
Slices below minimum size: billing (n=42)
Regression suite: 85/85 passed
```

## Branch rules

- Changes to prompts, model configs, tool schemas, guardrail rules and eval graders require owner review.
- Eval datasets live in a protected location; PRs that edit gold labels need a second reviewer.
- A change that edits the eval and the system in the same PR gets extra scrutiny (the eval can be bent to fit).

## Readiness review

Before a C3 or C4 release, answer in a short document:

| Area | Question |
|------|----------|
| Purpose | What is it for, and what is out of scope? |
| Evidence | Held-out results, slices, comparison to baseline, judge calibration |
| Safety | Red-team results, injection results, refusal and over-refusal |
| Privacy | Data flows, retention, redaction, vendor terms |
| Operations | Monitoring, alerts, runbook, on-call, rollback drill |
| Cost | Cost per request at expected volume; budget limits |
| Humans | Approvals, escalation path, user disclosures |
| Known gaps | What does not work, and how users are told |
| Owner | Named person accountable |

Use the readiness template in the plugin's shared `references/templates` folder. A reviewer who did not build the system signs it.

## Anti-patterns

| Anti-pattern | Fix |
|--------------|-----|
| Eval runs only when someone remembers | Wire into CI |
| Gate thresholds chosen after seeing results | Set them in advance, in a file |
| Flaky gate trusted anyway | Measure flake rate; fix or demote to soft |
| One person can merge prompt changes unreviewed | Branch protection for AI artifacts |
| No link between a deployed release and its eval run | Release id with lineage |
