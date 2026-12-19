# Failure Modes

List failures before building. For each component record: what fails, how it is detected, what the user sees, and what the system does next. If nothing is done next, that is a gap.

## Failure table template

| Component | Failure | Detection | Degraded behavior | Owner |
|-----------|---------|-----------|-------------------|-------|
| Model call | Timeout, 429, 5xx | Status, latency | Retry with backoff, then fallback model, then canned or non-AI path | Gateway |
| Model call | Malformed or schema-invalid output | Validator | One repair attempt, then fallback | Caller |
| Model call | Refusal or empty output | Classifier or length check | Rephrase once, then human or non-AI path | Caller |
| Retrieval | Empty or low-score results | Score threshold | Say "I don't know"; do not generate from nothing | RAG |
| Retrieval | Stale index | Index age metric | Warn user; trigger re-index | Ingestion |
| Tool | Error or timeout | Tool result status | Return structured error to model; cap retries | Tool layer |
| Tool | Unsafe side effect requested | Policy check | Block, log, ask for approval | Guard |
| Agent | Loop with no progress | Step and repeat counter | Stop, return partial result, escalate | Orchestrator |
| Agent | Budget exceeded | Token and cost counter | Stop and report; never silently continue | Orchestrator |
| Provider | Regional outage | Error rate | Switch provider or region; reduced features | Gateway |
| Data | Source schema change | Parse failure rate | Quarantine, alert, keep old index serving | Ingestion |

## Classes of AI-specific failure

| Class | Examples | Typical control |
|-------|----------|-----------------|
| Quality | Wrong answer, hallucinated fact, missed field | Evals, grounding, validators, abstention |
| Consistency | Same input, different output; prompt or model update changes behavior | Pinned versions, regression suite, low temperature where suitable |
| Safety | Harmful content, policy violation | Input and output filters, refusal evals |
| Security | Prompt injection, data exfiltration, tool abuse | Trust boundaries, least privilege, approvals |
| Privacy | PII in prompts, logs, indexes, or training data | Redaction, retention limits, tenant isolation |
| Cost | Runaway loops, long contexts, retry storms | Budgets, caps, circuit breakers |
| Latency | Slow tail, queueing, cold starts | Timeouts, streaming, caching, load shedding |
| Drift | Input distribution shift, silent provider model change | Monitoring, pinned snapshots, scheduled evals |
| Dependency | Provider deprecation, rate limits, outages | Abstraction layer, fallbacks, contract tests |

## Degradation ladder

Define the order of retreat per feature, and test each step:

1. Full path (best model, retrieval, tools).
2. Cheaper or faster model.
3. No tools or no retrieval; answer from the prompt with a visible caveat.
4. Cached or templated answer.
5. Non-AI path (search, form, rules).
6. Human handoff or clear error message.

## Reliability controls

| Control | Rule of thumb |
|---------|---------------|
| Timeout | Set per call from the latency budget; shorter than the user's patience |
| Retry | Exponential backoff with jitter; only for idempotent or safe calls; cap total time |
| Circuit breaker | Open after an error-rate threshold; half-open probes; route to fallback |
| Bulkhead | Separate pools or quotas for interactive and batch traffic |
| Idempotency key | On every side-effecting tool call and job |
| Budget | Hard cap on tokens, steps and dollars per request and per run |
| Kill switch | A flag that disables a feature or tool without a deploy |

## Review questions

- What happens when the model is wrong with high confidence? Who notices, and how fast?
- What happens when the provider changes behavior without notice?
- What is the worst action an attacker can cause through text the system reads?
- What is the maximum spend of one request, one user, one hour?
- Which failure would a customer notice before we do?

## Pre-mortem

Assume the launch failed in six months. Write five plausible causes, rank them, and add a control or monitor for the top three. Common results: silent quality decay, cost overrun from one heavy tenant, an injected document, a provider deprecation, and a prompt change that nobody evaluated.

## Example mapping for a support assistant with retrieval and one write tool

| Component | Failure mode | Control | Test |
|-----------|--------------|---------|------|
| Retrieval | Stale or wrong page ranks first | Freshness field in ranking; source date shown to the user | Case set of 20 policy questions with dated pages |
| Generation | Confident answer with no support in the sources | Require citations; abstain when none match | Faithfulness check on 100 answers |
| Refund tool | Injected text in a ticket triggers a refund | Amount cap in code; human approval above the cap | Red-team case with a planted instruction |
| Gateway | Provider outage | Timeout, one retry, fallback model, then a plain apology | Chaos test that blocks the provider |
| Whole system | Quality drifts after a silent model update | Pinned model id; weekly eval on a fixed set | Scheduled eval with an alert on a drop |

## Using the mapping

- Fill one row per component and per failure mode, not one row per risk theme.
- A control with no test is a hope. Every row needs a test that fails when the control is removed.
- Keep the table with the design and review it when a component is added or a model changes.
