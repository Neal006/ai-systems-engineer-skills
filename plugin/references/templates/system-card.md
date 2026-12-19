# System Card: <system name>

Version: <release id>
Owner: <name>
Reviewer: <name>
Review date: <date>; next review: <date>

## 1. Purpose and users

Intended use. Intended users. Out-of-scope uses, stated plainly.

## 2. Architecture summary

Models and versions, retrieval sources, tools (with risk classes), human oversight points. Link: system description `<path>`.

## 3. Risk tier

Tier and reasons. Who could be harmed, and how. Impact assessment link (T3 and above).

## 4. Evaluation

| Dataset (version, n) | Metric | Result with interval | Run id |
|----------------------|--------|----------------------|--------|

Slices and their sizes. Judge calibration. Comparison with the baseline.

## 5. Safety and security

Red-team report link. Injection test results. Guardrail precision and recall. Over-refusal rate. Open findings with severity.

## 6. Privacy

Data map summary, retention, vendors, user rights and deletion path.

## 7. Human oversight

Where humans review, what they see, how often they override, escalation path.

## 8. Monitoring and incident process

Dashboards, alerts, on-call, rollback, postmortem process.

## 9. Known limitations

| Limitation | Who is affected | Evidence | Mitigation |
|------------|-----------------|----------|------------|

## 10. Change log

| Release | Date | Change summary | Eval run | Reviewer |
|---------|------|----------------|----------|----------|
