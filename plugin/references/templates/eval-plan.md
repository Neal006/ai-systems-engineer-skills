# Eval Plan: <feature or change name>

Change id: <C-001>
Owner: <name>
Written before building: yes | no (if no, explain)

## 1. Criteria and checks

| Criterion | Check type (code, reference, rubric, judge) | Metric | Threshold |
|-----------|---------------------------------------------|--------|-----------|

Primary metric: <name>. Guardrail metrics (must not regress): <list>.

## 2. Dataset

| Split | Source | Size | Slices | Labeling guideline version | Agreement |
|-------|--------|------|--------|----------------------------|-----------|
| dev | | | | | |
| test (held-out) | | | | | |
| regression | | | | | |

Coverage: typical, hard, edge, negative, adversarial. Leakage check result: <counts>.

## 3. Baselines

| Baseline | Description | Effort given | Result with interval |
|----------|-------------|--------------|----------------------|
| Non-AI | | | |
| Simple prompt | | | |
| Current system | | | |

## 4. Judges

Judge model and version, rubric version, calibration set size, agreement with humans (kappa), known biases and mitigations.

## 5. Comparison method

Paired comparison on the same cases. Interval method: <Wilson | paired bootstrap>. Repeats for nondeterminism: <n>. Slices reported with minimum size <n>.

## 6. Cost and run plan

Smoke set <n cases, time, cost>. Standard set <...>. Release set <...>. Spend cap: <usd>.

## 7. Gates

Rules for pass, inconclusive and fail, written before the first run (see `evals/gates.yaml` in your repository).

## 8. Known gaps

Slices or failure types the eval cannot see yet, and the plan to add them.
