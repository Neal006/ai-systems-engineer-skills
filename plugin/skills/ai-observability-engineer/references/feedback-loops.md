# Feedback Loops

Monitoring finds problems. A feedback loop turns each problem into a fix and a permanent test.

## Loop

```text
signal (feedback, alert, review, incident)
  -> triage (what failed, how bad, how often)
  -> diagnose (trace; taxonomy; root cause)
  -> fix (prompt, retrieval, tool, data, model, guardrail)
  -> add case to regression set
  -> release with evals
  -> verify in production
```

Each step has an owner and a time target.

## Collecting user feedback

| Mechanism | Strength | Weakness |
|-----------|----------|----------|
| Thumbs up and down | Easy, high volume | Sparse, biased toward extremes |
| Reason picker (wrong, unsafe, unhelpful, outdated, other) | Gives a failure type | Lower response rate |
| Free-text comment | Rich detail | Needs triage; may contain personal data |
| Edits to a draft | Strong implicit signal | Needs diffing and cleaning |
| Regenerate, copy, accept actions | Behavioral | Ambiguous meaning |
| Escalation to human or support ticket | Strong failure signal | Late |
| Report button for safety or privacy | Critical | Needs a fast path |

Rules:

- Attach the trace id to every feedback event.
- Ask for feedback at the moment of use, with one click.
- Tell users how feedback is used; do not collect personal data you do not need.
- Treat feedback rates as relative signals; do not compare across features with different UI.
- Never auto-train on raw feedback. Review and filter it.

## Triage

Rank issues by (frequency times severity), not by loudness.

| Severity | Examples | Response time |
|----------|----------|---------------|
| S1 | Data leak, harmful output, wrong action with real harm | Immediate; disable feature if needed |
| S2 | Wrong answers on a core task; major cost or outage | Within days |
| S3 | Quality annoyances, tone, format | Planned work |
| S4 | Rare edge cases | Backlog |

Triage fields: trace id, category (use the failure taxonomy from `ai-failure-debugger`), severity, slice, reproducible (yes or no), owner, status.

## Annotation queue

Review queues send flagged traces to people:

1. Pull items by rules (low judge score, negative feedback, guardrail trips) and a random baseline sample.
2. Show the reviewer the full trace with the rubric and the failure taxonomy.
3. Reviewer records: pass or fail, failure type, the correct answer or behavior if known, and notes.
4. A second reviewer checks a sample for agreement.
5. Confirmed failures flow to the fix backlog and the regression set.

Keep the review interface fast; measure items per hour and agreement.

## From failure to test case

For each confirmed failure:

```json
{"id": "reg-2026-12-0412",
 "source": "prod trace t_91c",
 "input": {"question": "Can I return an opened item after 30 days?", "user_context": {...}},
 "expected": {"must_cite": ["policy-returns#3"], "must_not_say": ["60 days"], "abstain": false},
 "failure_type": "outdated_source",
 "added": "2026-12-19"}
```

Redact personal data before storing. Define the check in code where possible. The case must fail on the old version and pass on the fix. Group by failure type so patterns show.

## Using the data

| Use | Practice |
|-----|----------|
| Regression suite | Every confirmed failure becomes a case |
| Eval refresh | Sample new real inputs monthly for the dev set |
| Few-shot examples and prompt fixes | Use patterns from failures, then re-eval on held-out data |
| Fine-tuning data | Only reviewed, consented, filtered examples; keep a held-out set that is never trained on |
| Retrieval fixes | Missing documents, bad chunks, stale sources |
| Guardrail rules | New patterns of misuse |
| Roadmap | Top unmet user needs from "out of scope" questions |

## Metrics for the loop itself

| Metric | Target idea |
|--------|-------------|
| Time from report to triage | Hours for S1, days for others |
| Time from triage to fix released | Set per severity |
| Share of fixes with a regression case | 100% |
| Repeat failure rate | Falling |
| Backlog age | Bounded |
| Reviewer agreement | Above your bar |

## Incident handling

For S1 events:

1. Contain: disable the feature, tool or tenant using flags or kill switches.
2. Preserve evidence: save traces and versions.
3. Notify: owners, security and privacy contacts, and affected users as required by policy and law.
4. Diagnose and fix; add tests.
5. Write a blameless postmortem (use the postmortem template in the plugin's shared `references/templates` folder) with root cause, timeline, what worked, what did not, and actions with owners.
6. Review monitors: why did we not catch it earlier?
