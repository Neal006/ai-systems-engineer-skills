# System Description: <system name>

Owner: <name>
Risk tier: <T1 minimal | T2 limited | T3 high> (rationale: <one line>)
Last verified against code: <date, commit>

## 1. Purpose

What job the system does, for whom, and what it must not do.

## 2. Request flow

1. <entry point, `path::symbol`>
2. <step>
3. <output>

## 3. Model calls

| Call | Provider and model id | Settings | Timeout | Token limit | Prompt id and version | Fallback |
|------|----------------------|----------|---------|-------------|-----------------------|----------|

## 4. Retrieval and data

| Source | Parser and chunking | Embedding model | Index and build id | Permission filter (where) | Freshness lag |
|--------|---------------------|-----------------|--------------------|---------------------------|---------------|

## 5. Tools and agents

| Tool | Risk class | Credential and scope | Approval rule | Limits |
|------|-----------|----------------------|---------------|--------|

Loop limits: steps <n>, time <s>, spend <usd>. Stop conditions: <list>.

## 6. Guardrails and privacy

| Guardrail | Layer | Enforced at (`path::symbol`) | Measured precision and recall |
|-----------|-------|------------------------------|-------------------------------|

Personal data stores and retention: <list>. Vendors receiving data: <list>.

## 7. Evaluation

| Dataset (version) | Grader (version) | Metric | Latest result with interval | Run id |
|-------------------|------------------|--------|-----------------------------|--------|

Regression suite size: <n>. CI gate: <file>.

## 8. Release and operations

How changes ship: <flags, aliases, stages>. Rollback: <steps>. Monitoring: <dashboards, alerts>. Runbook: <path>.

## 9. Known gaps

Each gap with its source (observation id, finding id or assumption id).
