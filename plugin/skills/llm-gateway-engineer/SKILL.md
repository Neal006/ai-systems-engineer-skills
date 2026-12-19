---
name: llm-gateway-engineer
description: Builds the reliability, routing, caching and cost-control layer between applications and LLM providers, including timeouts, retries, fallbacks, rate limits, budgets, streaming and batch use. Use when integrating LLM APIs into a service, adding multi-provider fallback or model routing, reducing token cost or latency, handling rate limits and outages, or building an internal LLM gateway.
license: MIT
metadata:
  author: https://github.com/Neal006
  version: "0.1.0"
  domain: llm-apps
  triggers: LLM gateway, provider fallback, retry backoff, rate limit 429, model routing, semantic cache, prompt caching, token budget, streaming, batch API, cost per request, latency budget, multi-provider
  role: engineer
  scope: implementation
  output-format: code
  related-skills: ai-observability-engineer, ai-release-engineer, ai-systems-architect, inference-serving-engineer, prompt-context-engineer
---

# LLM Gateway Engineer

Owns the single choke point for model calls: one interface, one place for keys, limits, retries, routing, caching, logging and spend control.

## When to Use This Skill

- Calling a hosted LLM API from a service for the first time, or hardening it
- Adding fallbacks across models or providers
- Routing requests by difficulty, cost, language or tenant
- Cutting cost or latency with caching, batching, shorter prompts or smaller models
- Handling 429s, timeouts, partial streams and provider outages
- Setting budgets and rate limits per user, tenant or feature

## Core Workflow

1. **Set the contract** — Define one internal interface for completion, embedding and rerank calls, with typed requests, normalized errors and usage records. Applications never import a provider SDK directly.
2. **Bound every call** — Apply timeout, max output tokens, retry policy, concurrency limit and a spend cap to each call class (interactive, batch, background). Make side-effect calls idempotent.
3. **Route and fall back** — Choose the model by task and budget, define the fallback chain, and test each fallback as a first-class path with the eval set (see `references/routing-and-caching.md`).
4. **Cache and shrink** — Use provider prompt caching with stable prefixes, exact-match response caching where safe, and semantic caching only after measuring wrong-hit rate. Trim tokens before adding hardware.
5. **Meter and alert** — Record model id, tokens, latency, cost, cache hit, retries and outcome per call, and alert on error rate, p95 latency, spend rate and fallback share.

## Reference Guide

| Topic | Reference | Load When |
|-------|-----------|-----------|
| Reliability patterns | `references/reliability-patterns.md` | Timeouts, retries, circuit breakers, rate limits, streaming failures, idempotency |
| Routing and caching | `references/routing-and-caching.md` | Fallback chains, routers, cascades, prompt, exact and semantic caches |
| Cost and latency | `references/cost-and-latency.md` | Token economics, budgets, batch API, latency budgets, load testing |

## Core Interface

```python
from dataclasses import dataclass

@dataclass(frozen=True)
class LLMRequest:
    task: str                 # routes to a model policy
    messages: list[dict]
    max_output_tokens: int
    timeout_s: float
    tenant_id: str
    idempotency_key: str | None = None

@dataclass(frozen=True)
class LLMResult:
    text: str
    model: str                # resolved snapshot id returned by the provider
    input_tokens: int
    output_tokens: int
    latency_ms: int
    cache_hit: bool
    attempts: int
    fallback_used: bool

class Gateway:
    def complete(self, req: LLMRequest) -> LLMResult: ...  # raises GatewayError with a stable code
```

## Constraints

### MUST DO
- Put timeout, max output tokens and a retry cap on every call
- Retry only transient errors, with exponential backoff, jitter and a total time cap
- Honor provider rate-limit headers and retry-after hints
- Record the resolved model id and token usage on every call
- Test each fallback with the real eval set, not only with a connectivity check
- Keep tenant ids in cache keys, quotas and logs
- Enforce per-request, per-user and per-tenant spend caps
- Load keys from a secrets manager and rotate them

### MUST NOT DO
- Call provider SDKs from application code outside the gateway
- Retry non-idempotent tool calls without an idempotency key
- Retry on 4xx errors that are caused by the request itself
- Fall back to a model that has never been evaluated on the task
- Share cache entries across tenants
- Log full prompts without redaction and a retention limit
- Let a retry storm amplify a provider incident
- Pin to an alias that can silently change in production

## Output Templates

When implementing the gateway layer, provide:
1. The internal interface and error codes
2. Per-class call policies (timeout, tokens, retries, concurrency, budget)
3. Routing and fallback table with evaluated quality per route
4. Cache design: keys, TTLs, tenant isolation, expected hit rate
5. Dashboards and alerts for errors, latency, spend and fallback rate

## Knowledge Reference

Exponential backoff with jitter, circuit breaker, bulkhead, retry-after, idempotency key, hedged requests, prompt caching, semantic cache, model cascade, router, token bucket, batch API, time to first token, tokens per second, spend cap, provider abstraction
