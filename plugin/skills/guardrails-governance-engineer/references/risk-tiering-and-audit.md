# Risk Tiering and Audit

Governance answers four questions: How risky is this use? Who is accountable? What controls match the risk? Can we show it?

This file is engineering guidance, not legal advice. Laws and standards differ by place and change over time; confirm the current text with your legal or compliance team.

## Risk tier factors

| Factor | Low | Higher |
|--------|-----|--------|
| Decision impact | Drafting help; a person decides | Affects rights, money, health, safety, employment, education, legal status |
| Autonomy | Suggests | Acts; chains of actions |
| Users | Internal staff | Public, minors, vulnerable people |
| Data | Public or non-personal | Personal, sensitive, confidential |
| Reversibility | Easy to undo | Hard or impossible to undo |
| Scale | Few users | Many users or automated volume |
| Transparency | Users know it is AI and can contest | Hidden or hard to contest |

## Example tiers and controls

| Tier | Example | Required controls |
|------|---------|-------------------|
| T1 Minimal | Internal text summarizer, human reads output | Basic eval, logging, owner |
| T2 Limited | Customer support assistant with citations | Eval with intervals, guardrails, disclosure, monitoring, escalation, rollback |
| T3 High | Assistant influencing credit, hiring, medical or legal outcomes; agent with write access to money or records | T2 plus impact assessment, human decision-maker with real authority, bias testing, audit trail, red-team, formal approval, periodic review |
| T4 Restricted | Uses prohibited by law or policy | Do not build |

Write your own tiers in your policy. The tier decides the review path and the release class used by `ai-release-engineer`.

## Human oversight that works

Oversight is real only if the human can understand, disagree and act.

| Requirement | Practice |
|-------------|----------|
| Information | Show evidence, sources and confidence, not only the answer |
| Time | Do not set volumes that make review a rubber stamp |
| Authority | The reviewer can override and is not punished for it |
| Skill | Train reviewers on failure modes and automation bias |
| Measure | Track override rates and reviewer agreement; investigate a near-zero override rate |
| Record | Log the decision and the reviewer's reason |

## Frameworks and regulation (orientation only)

| Source | What it gives |
|--------|---------------|
| NIST AI Risk Management Framework | Voluntary framework: govern, map, measure, manage |
| ISO/IEC 42001 | Management system standard for AI |
| EU AI Act | Regulation with risk categories, duties for high-risk systems, transparency duties, and rules for general-purpose models; has phased dates |
| Sector rules | Finance, health, employment, education, children's data and others |
| Privacy laws | GDPR and others: data rights, lawful basis, automated decision rules |

Map each control in your system to the framework item it supports, so audits become a lookup. Check the current official text; dates and guidance change.

## Audit log

Log consequential events with enough detail to reconstruct "who, what, when, under which version":

| Field | Example |
|-------|---------|
| Time and request id | 2026-12-19T10:02:11Z, r_8f2 |
| Actor | User id, service, approver id |
| Action | Tool name, target id, amount |
| Decision | Allowed, blocked, approved, denied, with rule id |
| Versions | Release id, prompt, model, guardrail versions |
| Evidence refs | Trace id, source ids |
| Outcome | Success, failure, error class |

Rules: append-only storage; access control; retention that matches law and policy; no raw sensitive content unless required; time-synchronized clocks; periodic integrity checks.

## System card

A system card is the one document that describes a deployed AI system for reviewers and users. Keep it with the code and update it on each release (use the system card template in the plugin's shared `references/templates` folder).

Sections:

1. Purpose, intended users, out-of-scope uses
2. Architecture summary, models and versions, tools, data sources
3. Risk tier and rationale; owner and reviewers
4. Evaluation: datasets, metrics with intervals, slices, known failure modes
5. Safety: red-team results, guardrails, refusals, over-refusal rates
6. Privacy: data map summary, retention, vendors
7. Human oversight and escalation
8. Monitoring, incident process, rollback
9. Limitations and user guidance
10. Change log with release ids

Claims in the card must link to evidence (eval run ids, test files). Remove claims you cannot back.

## Impact assessment (T3 and above)

Cover: who is affected and how, benefits and harms, groups at higher risk, fairness testing across relevant groups, alternatives considered, mitigation, residual risk, and sign-off. Test fairness with metrics suited to the decision (for example error rates by group), on data from the real population, with care about how group labels are collected and protected.

## Review cadence

| Event | Review |
|-------|--------|
| New feature or tier change | Full tiering and approval |
| C2 or higher release | Update the system card and run the safety suite |
| Incident | Postmortem and policy or test updates within a set time |
| Quarterly | Metrics, drift, guardrail performance, vendor changes |
| Yearly | Full re-assessment and policy review |
| Regulation change | Mapping update |

## Governance roles

| Role | Duty |
|------|------|
| System owner | Accountable for behavior, metrics and incidents |
| Reviewer (independent) | Checks evidence and signs the readiness review |
| Privacy and legal | Data, vendor and regulatory questions |
| Security | Threat model and tests |
| Operations | Monitoring, on-call, rollback |
| Executive sponsor | Accepts residual risk for T3 and above |

Name people, not teams, on each system card.

## Checklist

- [ ] Risk tier assigned and recorded with reasons
- [ ] Policy rules mapped to tests and owners
- [ ] Oversight design checked for real authority and time
- [ ] Audit log design reviewed
- [ ] System card current and evidence-linked
- [ ] Impact assessment done for T3 and above
- [ ] Review dates scheduled
