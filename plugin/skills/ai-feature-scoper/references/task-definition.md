# Task Definition

A task is defined when a stranger could label ten new inputs the same way the system should. If two reasonable people disagree on the right output, the task is not defined yet.

## Interview order

Ask one question per message. Stop when the next answer would not change the brief.

1. Who is the user, and what are they trying to finish? (not "what feature do you want")
2. How is it done today, by whom, and how long does it take?
3. What does a bad output cost? Which direction hurts more: a wrong answer shown, or a right answer withheld?
4. What must never happen? (legal, safety, brand, data)
5. What does the system have access to? (documents, APIs, user history)
6. Who reviews outputs, and how many can they review per day?
7. How will we know in a week that it works?

## Task statement

Write the task in one sentence with a verb, an input, an output and a consumer:

> Given a support ticket (text, up to 2,000 words), return the product area and urgency as JSON for the routing service.

Then list:

| Field | Content |
|-------|---------|
| Input | Type, size range, languages, source, known noise |
| Output | Format, schema, allowed values, length |
| Consumer | Human or system; what they do with it |
| In scope | Cases that must work |
| Out of scope | Cases the system must decline, route or flag |
| Ground truth | Who decides the right answer, and how |

## The ten-example sheet

Collect from real logs, tickets or interviews. Never invent them in a chat.

| # | Input | Expected output | Why it is here |
|---|-------|-----------------|----------------|
| 1 to 5 | Typical cases | The correct output | Coverage of the common path |
| 6 to 8 | Hard cases | The correct output | Ambiguity, long input, mixed language, typos |
| 9 to 10 | Should refuse or route | Refusal or handoff | Out-of-scope and unsafe inputs |

These become the seed of the eval set. Keep them in the brief and move them into the eval dataset when the build starts.

## Labelability check

1. Give the ten inputs, without answers, to two people who know the domain.
2. Compare their labels with each other and with yours.
3. Disagreement above roughly one in five means the task or the output space is ambiguous. Fix the definition (merge labels, add a rule, add an "unclear" option) before building.

## Output space design

| Choice | Advice |
|--------|--------|
| Free text versus structured | Use structured output when a system consumes it |
| Label set | Few, mutually exclusive, with a defined "other" or "unclear" |
| Scores | Prefer categories with definitions over 1 to 10 scales |
| Citations | Required when users must verify answers |
| Confidence | Ask only if you will act on it; calibrate before trusting it |

## Scope boundaries

State what the system does when the input is outside scope:

- **Refuse** with a short reason (safety, policy)
- **Route** to a person or another system
- **Ask** a clarifying question, at most once
- **Answer with a caveat** only when a wrong answer is cheap

Boundaries are testable. Each one gets at least two eval cases.

## Red flags that the task is not ready

- The output is "a good summary" with no reader or length
- No one can say what a wrong answer costs
- The only examples are the ones the stakeholder wrote from memory
- Ground truth depends on one person's taste
- The consumer cannot handle a refusal or an empty result
- The data the system needs is not accessible to it

## Hand-off

The task sheet goes to design as the contract. A change to the task statement after design starts is a scope change; re-run the labelability check.
