---
name: guardrails-governance-engineer
description: Designs guardrails and governance for AI systems, covering input and output filters, PII and privacy controls, refusal and escalation policy, risk tiering, human oversight, audit logs, system cards and regulatory mapping. Use when adding safety filters, handling personal data in prompts or retrieval, writing an AI use policy or system card, tiering a feature by risk, or preparing evidence for audit or compliance.
license: MIT
metadata:
  author: https://github.com/Neal006
  version: "0.1.0"
  domain: safety
  triggers: guardrails, content filter, PII redaction, AI governance, risk tier, system card, model card, audit log, AI policy, EU AI Act, NIST AI RMF, human oversight, compliance, refusal policy, data privacy
  role: specialist
  scope: design
  output-format: document
  related-skills: ai-data-engineer, ai-feature-scoper, ai-observability-engineer, ai-release-engineer, ai-security-engineer, prompt-context-engineer, rag-systems-engineer
---

# Guardrails and Governance Engineer

Puts limits around AI behavior in code and in process, and keeps the evidence that the limits work. Guardrails reduce harm; governance shows who decided what and why.

## When to Use This Skill

- Adding input and output checks to an AI feature
- Handling personal or confidential data in prompts, retrieval and logs
- Defining what the system must refuse, escalate or hand to a human
- Tiering features by risk and setting the required controls
- Writing a system card, AI use policy or audit trail
- Mapping a system to a framework or regulation for review

## Core Workflow

1. **Tier the risk** — Describe the use, users, decisions affected, data and autonomy. Assign a risk tier that sets the required controls and approvals (see `references/risk-tiering-and-audit.md`).
2. **Set the policy** — Write what the system may do, must refuse, must escalate and must disclose, in testable terms. Name the owner.
3. **Place guardrails** — Choose layers (input, retrieval, tool, output, rate) and implement them in code with measured precision and recall (see `references/guardrails-patterns.md`).
4. **Protect data** — Minimize, redact, control access and retention for personal and confidential data across prompts, retrieval, logs and vendors (see `references/pii-and-privacy.md`).
5. **Prove and record** — Test guardrails with attack and benign sets, record results in a system card, keep audit logs and review on a schedule.

## Reference Guide

| Topic | Reference | Load When |
|-------|-----------|-----------|
| Guardrail patterns | `references/guardrails-patterns.md` | Filters, classifiers, structured checks, refusals, escalation, testing |
| PII and privacy | `references/pii-and-privacy.md` | Redaction, minimization, retention, vendors, user rights, logs |
| Risk tiering and audit | `references/risk-tiering-and-audit.md` | Tiers, oversight, system cards, audit logs, frameworks, review cadence |

## Guardrail Layers

| Layer | Examples | Notes |
|-------|----------|-------|
| Input | Length limits, PII detection, injection screening, topic scope | Cheap, early |
| Retrieval | Permission filters, source allowlists, freshness limits | Enforce in the index query |
| Tool | Scopes, approvals, argument validation, rate limits | Strongest controls |
| Output | Schema check, policy classifier, citation check, PII scan, link and image filter | Catches model errors |
| Process | Human review, escalation, disclosure to users | For high-impact cases |
| Platform | Quotas, kill switches, audit logs, monitoring | Always on |

## Constraints

### MUST DO
- Assign a risk tier and an accountable owner before launch
- Write policy rules in testable terms and test them
- Measure each guardrail's precision and recall on labeled attack and benign sets
- Enforce hard rules in code; treat prompts as soft guidance
- Minimize personal data in prompts, retrieval and logs, and set retention
- Give users a path to escalate to a human where decisions affect them
- Keep audit logs of consequential actions and approvals
- Review the policy, tests and system card on a schedule and after incidents
- Log every blocked and every overridden decision so the rules can be tuned from real cases
- Set a named owner and a review date for each policy rule

### MUST NOT DO
- Count a system prompt instruction as a guardrail
- Ship a filter with unknown false-positive and false-negative rates
- Send sensitive data to a vendor without a contract, region and retention check
- Store raw prompts with personal data indefinitely
- Use the model alone to make high-impact decisions about people
- Hide from users that they are talking to an AI where disclosure is expected or required
- Treat compliance as a one-time document
- Block so broadly that the feature fails its purpose; measure over-refusal
- Copy a policy from another company without testing it on your own traffic

## Output Templates

When delivering governance work, provide:
1. Risk tier record: use, users, data, autonomy, impact, tier, required controls
2. Policy table: rule, enforcement point, test id, owner
3. Guardrail evaluation: precision, recall, over-refusal, latency, cost
4. Privacy design: data map, redaction, retention, vendors
5. System card and audit plan, with review dates

## Knowledge Reference

Content moderation, policy classifier, PII detection, redaction, data minimization, retention, data subject rights, human-in-the-loop, escalation, risk tier, system card, model card, audit log, NIST AI RMF, EU AI Act risk categories, ISO/IEC 42001, impact assessment, disclosure
