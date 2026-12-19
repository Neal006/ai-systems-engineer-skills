# Failure Taxonomy

Classify before fixing. The class tells you where to look, which owner to involve and which regression case to add. Work from the cheapest check to the most expensive.

## Triage order

1. Was the input what we expected (size, language, encoding, injection text)?
2. Did retrieval return what the answer needed?
3. Did tools return correct results?
4. Was the prompt assembled correctly (all parts present, order, truncation)?
5. Did the model have what it needed and still fail?
6. Was output handled correctly after generation (parsing, post-processing)?
7. Is the evaluation itself wrong?

## Classes

| Class | Symptom | Check | Typical fix |
|-------|---------|-------|-------------|
| Input | Odd characters, huge text, wrong language, hidden instructions | Inspect the raw input and its preprocessing | Normalize, truncate with intent, route by language, treat as untrusted |
| Retrieval miss | Answer lacks a fact that exists in the corpus | Run the query alone; is the right chunk in top-k? | Chunking, query rewrite, hybrid search, reranker, metadata filter |
| Retrieval noise | Right chunk present but buried by irrelevant ones | Look at ranks and scores | Rerank, lower k, dedupe, add filters |
| Stale or wrong source | Answer follows an old or conflicting document | Check document dates and versions in the trace | Freshness filters, versioned index, source ranking |
| Prompt assembly | Missing system text, wrong template variable, truncated context | Diff the prompt as sent against the template | Fix template, add assertions on assembled prompts |
| Context overflow | Early instructions or facts ignored in long contexts | Count tokens; test with shorter context | Compress, summarize, reorder, split steps |
| Instruction conflict | Model follows one instruction and violates another | Read the prompt for contradictions | Rewrite, set priorities, move rules to code |
| Capability gap | Model cannot do the task even with perfect inputs | Run on a stronger model; test the step in isolation | Decompose, add tools, change model, adapt |
| Hallucination | Unsupported claim | Compare claim with sources in the trace | Ground, require citations, allow abstention, validate |
| Format failure | Invalid JSON, wrong schema, extra prose | Run the validator on raw output | Structured output mode, schema, repair step, retries |
| Tool error | Wrong arguments, ignored errors, wrong tool | Read tool calls and results step by step | Clearer tool descriptions, stricter schemas, better error messages |
| Orchestration | Loop, premature stop, lost state | Count steps; inspect state between steps | Step caps, progress checks, checkpoints, simpler flow |
| Post-processing | Correct output mangled after generation | Compare raw model output with final | Fix parser or formatter |
| Evaluation error | Score changed, behavior did not | Re-read the case and the judge's reasoning | Fix labels, rubric or judge; re-baseline |
| Environment | Provider outage, latency, rate limit, snapshot change | Provider status, request ids, headers, model id in the response | Retries, fallbacks, pin snapshots |

## Quick discriminators

| Question | If yes | If no |
|----------|--------|-------|
| Does the correct answer appear in the retrieved text? | Generation problem | Retrieval problem |
| Does a stronger model fix it with the same input? | Capability gap | Input, prompt or data problem |
| Does it pass when the prompt is shortened? | Context overflow or conflict | Look elsewhere |
| Does the raw output pass the validator? | Post-processing problem | Format failure |
| Does the failure appear on the previous release? | Old bug or eval drift | Regression; bisect |
| Does the failure depend on user or tenant? | Data, permissions or state | Global cause |

## Evidence rules

- Quote the span of the trace that supports the class: the missing chunk, the bad tool result, the conflicting instruction.
- A model's own explanation of its error is a hypothesis, not evidence.
- If two classes fit, run the discriminator that separates them before choosing.

## Regression cases by class

| Class | Case to add |
|-------|-------------|
| Retrieval miss | Query plus the expected chunk ids; retrieval-only test |
| Hallucination | Question, sources, and the unsupported claim as a negative check |
| Format failure | The raw input that produced it; validator test |
| Tool error | Recorded tool conversation as a replay test |
| Orchestration | Task with a step cap and expected end state |
| Instruction conflict | Inputs that trigger each side of the conflict |

## Severity (for triage, not for the fix)

| Level | Meaning |
|-------|---------|
| S1 | Harm, data exposure, or unauthorized action; stop and escalate |
| S2 | Wrong answers at scale or on a critical path |
| S3 | Wrong answers on a narrow class of inputs |
| S4 | Cosmetic or rare |

S1 findings go to the security and incident process before any debugging continues.

## Worked example: tagging one failure

Report: "The support bot told a customer the refund window is 60 days. It is 30."

1. Read the trace. The retrieval step returned the old policy page (dated last year) at rank 1 and the current page at rank 4.
2. The answer matches the rank 1 page, so the model used what it was given. This is not a generation error.
3. Tag the first wrong step: retrieval, stale source. Second tag: freshness metadata not used in ranking.
4. Severity: S2 if many answers use old pages, S3 if only this page is old.
5. Fix candidates: re-index the page, add a recency filter, add a test case that asks about the refund window. The test case goes into the regression set before the fix is merged.
