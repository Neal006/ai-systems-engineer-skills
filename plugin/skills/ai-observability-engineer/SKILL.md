---
name: ai-observability-engineer
description: Instruments AI systems in production, covering tracing of model, retrieval and tool calls, quality monitoring, cost and latency metrics, drift detection, user feedback loops, sampling for review and alerting. Use when adding tracing or logging to an LLM app or agent, building quality dashboards, detecting drift or regressions in production, setting alerts, or turning production failures into eval cases.
license: MIT
metadata:
  author: https://github.com/Neal006
  version: "0.1.0"
  domain: observability
  triggers: tracing, observability, OpenTelemetry, LLM monitoring, quality monitoring, drift detection, production evals, feedback loop, cost dashboard, latency metrics, trace sampling, alerting, LangSmith, Langfuse
  role: engineer
  scope: implementation
  output-format: code
  related-skills: ai-failure-debugger, ai-release-engineer, eval-engineer, guardrails-governance-engineer, inference-serving-engineer, llm-gateway-engineer
---

# AI Observability Engineer

Makes AI behavior visible after release. A team that cannot see which prompt, model and context produced an answer cannot debug it, improve it or defend it.

## When to Use This Skill

- Adding traces to an LLM application, RAG pipeline or agent
- Building dashboards for quality, cost, latency and safety
- Detecting regressions and drift in production
- Sampling live traffic for human or judge review
- Collecting and using user feedback
- Setting alerts and writing runbooks

## Core Workflow

1. **Define the questions** — List what the team must answer: Is it working? Is it safe? What does it cost? What changed? Why did this answer happen? Pick signals for each.
2. **Instrument** — Trace each request as a tree (request, retrieval, model calls, tool calls, guardrails) with versions, tokens, cost, latency and outcome. Redact sensitive data at the source (see `references/tracing.md`).
3. **Measure quality online** — Combine cheap code checks on every request, judge scoring on a sample, user signals, and human review of a sample (see `references/quality-monitoring.md`).
4. **Alert and respond** — Set alerts on symptoms users feel and on budgets, with thresholds from baselines and a runbook per alert.
5. **Close the loop** — Route failures and feedback into triage, add confirmed cases to the regression set, and track fix rates (see `references/feedback-loops.md`).

## Reference Guide

| Topic | Reference | Load When |
|-------|-----------|-----------|
| Tracing | `references/tracing.md` | Span design, attributes, OpenTelemetry, redaction, sampling, storage |
| Quality monitoring | `references/quality-monitoring.md` | Online metrics, judges on samples, drift, dashboards, alerts |
| Feedback loops | `references/feedback-loops.md` | User feedback, triage, labeling queues, regression set growth |

## Signals

| Group | Signals |
|-------|---------|
| Reliability | Error rate, timeout rate, retry rate, fallback rate |
| Latency | TTFT, total time, per-stage time, p50 p95 p99 |
| Cost | Tokens in and out, cost per request, per user, per feature, cache hit rate |
| Quality | Code-check pass rate, judge score on samples, citation validity, abstain rate, edit and regenerate rate |
| Safety | Guardrail trips, refusals, injection flags, PII detections |
| Behavior | Tool call counts, steps per run, loop and budget stops |
| Usage | Requests by feature, language, tenant; new input patterns |
| Change | Release id, prompt, model and index versions per request |

## Constraints

### MUST DO
- Attach prompt, model, index and release versions to every trace
- Record tokens, cost and latency per model call and per request
- Redact secrets and personal data before storage; set retention
- Link user feedback to the trace that produced the answer
- Sample traffic for review, stratified by slice and including low-confidence cases
- Alert on user-visible symptoms and on cost budgets, each with a runbook
- Keep dashboards that show change markers for releases
- Feed confirmed production failures into the regression suite

### MUST NOT DO
- Store raw prompts and outputs with personal data without a basis and access control
- Log API keys, tokens or full documents
- Rely on one averaged quality number
- Alert on every anomaly; alert fatigue hides real incidents
- Treat thumbs-up rates as ground truth; they are biased and sparse
- Sample only errors; you will miss silent quality loss
- Keep traces forever by default
- Let observability calls slow or break the request path

## Output Templates

When delivering an observability plan or change, provide:
1. Question-to-signal map
2. Trace schema: spans, attributes, redaction rules, sampling and retention
3. Dashboard list with metric definitions
4. Alert table: signal, threshold, severity, owner, runbook link
5. Feedback and triage workflow, with the path into the eval set

## Knowledge Reference

Trace, span, OpenTelemetry GenAI conventions, token accounting, head and tail sampling, redaction, online evaluation, judge sampling, drift detection, population stability index, embedding drift, user feedback, annotation queue, alert fatigue, SLO, runbook, regression set
