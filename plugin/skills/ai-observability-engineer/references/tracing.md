# Tracing

A trace is the full story of one request: what came in, what context was built, what each model and tool did, and what went out. It is the first thing opened in any incident.

## Trace shape

```text
request (user, tenant, feature, release_id)
├── guardrail.input
├── retrieve (index_version, query, k, filters_hash)
│   ├── search.dense
│   ├── search.keyword
│   └── rerank
├── llm.call (model, prompt_version, tokens_in, tokens_out, latency, cost, finish_reason)
├── tool.call (name, args_hash, status, latency, result_size)
├── llm.call
├── guardrail.output
└── response (status, citations_valid, abstained)
```

For agents, each step is a child span under a run span; sub-agents add their own subtree with the parent id.

## Attributes

| Span | Attributes |
|------|-----------|
| request | request id, user id (pseudonymous), tenant, feature, release id, client version, language |
| llm.call | provider, model id, prompt id and version, settings, input tokens, output tokens, cached tokens, cost, time to first token, total time, finish reason, retries, fallback used |
| retrieve | index version, embedding model, query hash, top k, filters hash, scores (summary), chunk ids returned |
| tool.call | tool name and version, argument hash, status, error class, latency, result size, approval id |
| guardrail | rule id and version, decision, category, latency |
| response | status, length, abstained, citations valid, safety flags |

Use OpenTelemetry with its generative AI semantic conventions where your tooling supports them; check the current convention names, because they are still evolving. Many LLM observability tools (for example LangSmith, Langfuse, Arize Phoenix and OpenTelemetry backends) accept OpenTelemetry traces.

## Instrumentation example

```python
from opentelemetry import trace
tracer = trace.get_tracer("support-ai")

def call_llm(req, ctx):
    with tracer.start_as_current_span("llm.call") as span:
        span.set_attribute("llm.model", req.model)
        span.set_attribute("prompt.id", req.prompt_id)
        span.set_attribute("prompt.version", req.prompt_version)
        result = gateway.complete(req)
        span.set_attribute("llm.tokens.input", result.usage.input_tokens)
        span.set_attribute("llm.tokens.output", result.usage.output_tokens)
        span.set_attribute("llm.cost_usd", result.cost_usd)
        span.set_attribute("llm.finish_reason", result.finish_reason)
        return result
```

Put instrumentation in the gateway and harness, so every call is covered and application code stays clean.

## Content capture and privacy

Prompts and outputs are the most useful and the most sensitive data you have.

| Option | Use |
|--------|-----|
| Metadata only (ids, sizes, hashes) | Default for sensitive domains |
| Redacted content | Replace names, emails, numbers and secrets with typed placeholders before export |
| Full content in a restricted store | Short retention, strict access, audit log, for debugging and review samples |
| Opt-in capture per tenant | When contracts require it |

Rules: redact before data leaves the process; keep secrets out of prompts in the first place; never log full documents from retrieval, only ids and short snippets; set retention (for example 30 days for full content, longer for metadata); support deletion by user id; control who can read traces and log that access.

## Sampling

| Strategy | Use |
|----------|-----|
| Keep all metadata, sample content | Cost control with full counts |
| Head sampling (decide at the start) | Simple; may miss rare failures |
| Tail sampling (decide after the request ends) | Keep all errors, slow requests, guardrail trips, low judge scores, and a random 1 to 5% of the rest |
| Per-tenant or per-feature rates | Debug new releases at a higher rate for a while |

Always keep traces linked to negative user feedback and to incidents.

## Cost accounting

- Compute cost per call from token counts and a versioned price table.
- Include cached-token pricing and tool costs (search APIs, GPU time).
- Aggregate by feature, tenant, model and release.
- Alert on cost per request, and on daily spend against budget.

## Making traces useful

| Practice | Benefit |
|----------|---------|
| Consistent names and attributes | Queries across features |
| A trace link in every error report and feedback form | Fast debugging |
| Replay from a trace (re-run with stored inputs) | Reproduce and test fixes |
| Export trace to an eval case | Grow the regression set |
| Async export with a bounded queue | Telemetry never blocks requests |

## Checklist

- [ ] Every request has a trace id returned to the client or logged with errors
- [ ] Versions present on all llm and retrieval spans
- [ ] Token and cost fields present and checked against billing
- [ ] Redaction tested with seeded secrets and personal data
- [ ] Retention and access rules documented
- [ ] Tail sampling keeps errors and flagged requests
- [ ] Telemetry failure does not fail requests
