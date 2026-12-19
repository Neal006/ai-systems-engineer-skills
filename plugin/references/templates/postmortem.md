# Postmortem: <incident title>

Incident id: <I-2026-12-01>
Severity: <Critical | High | Medium | Low> (see `references/severity.md`)
Date and duration: <start to end>
Owner: <name>
Status: draft | reviewed | closed

A blameless review: it describes how the system and process allowed the failure, not who erred.

## 1. Summary

Three sentences: what happened, who was affected, how it was fixed.

## 2. Impact

Users or tenants affected, count and period. Data exposed or actions taken, if any. Cost incurred. Detection to resolution time.

## 3. Timeline

| Time | Event | Evidence (trace id, alert, message) |
|------|-------|-------------------------------------|

## 4. Root cause

Use the failure taxonomy: input, retrieval, prompt and context, model, tool, harness, data, guardrail, release, or infrastructure. State the first wrong step and why it was possible.

Versions in play: release id, prompt, model, index, tool schemas, guardrail rules.

## 5. Detection

How the problem was found. Why the monitors did not find it sooner. What signal would have.

## 6. What went well and what did not

Two short lists.

## 7. Actions

| Action | Type (fix, test, monitor, process, doc) | Owner | Due | Status |
|--------|----------------------------------------|-------|-----|--------|

Every confirmed failure gets a regression case. Record its id: <reg-...>.

## 8. Follow-ups

Policy, risk tier or system card changes. Customer or regulator notices, if required, with who decided.
