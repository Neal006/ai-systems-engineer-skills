# Reliability Patterns

Model APIs fail in ordinary ways: timeouts, rate limits, 5xx errors, truncated streams and slow tails. Treat every call as a network call to an unreliable service.

## Error classes

| Class | Examples | Retry? | Action |
|-------|----------|--------|--------|
| Transient | 408, 429, 500, 502, 503, 504, connection reset | Yes, bounded | Backoff with jitter; respect retry-after |
| Overload | Provider says overloaded or capacity | Yes, longer backoff | Consider fallback sooner |
| Client error | 400, 401, 403, 404, 422 | No | Fix request or credentials; alert |
| Content policy | Provider refusal or safety block | No (rephrase once at most) | Return a safe message or route to human |
| Context too long | Token limit exceeded | No | Truncate or compact, then one retry |
| Partial output | Stream cut mid-answer, max tokens hit | Depends | Detect `length` stop reason; continue or fail clearly |
| Quality failure | Invalid schema, empty output | Limited | One repair attempt, then fallback |

## Retry with backoff and jitter

```python
import random, time

def call_with_retries(fn, *, attempts=4, base=0.5, cap=8.0, budget_s=20.0):
    start = time.monotonic()
    for i in range(attempts):
        try:
            return fn()
        except TransientError as err:
            if i == attempts - 1 or time.monotonic() - start > budget_s:
                raise
            delay = err.retry_after or min(cap, base * 2**i)
            time.sleep(delay * random.uniform(0.5, 1.0))   # jitter avoids synchronized retries
```

- Cap total elapsed time, not only attempts; interactive calls need a short budget.
- Make retries visible: count attempts in the result and in metrics.
- Never retry inside a loop that also retries at a higher layer without coordination; multiply the attempts and you create a storm.

## Timeouts

| Call type | Starting point | Notes |
|-----------|----------------|-------|
| Interactive, non-streaming | 10 to 30 s | Match the user's patience, not the model's slowest case |
| Streaming | Connect timeout plus idle timeout between chunks | Whole-response cap as a backstop |
| Batch or background | Minutes | Use the provider's batch interface when available |
| Embedding and rerank | 2 to 10 s | Cheap calls; fail fast |

Set both connect and read timeouts. A timeout without a fallback only moves the failure.

## Circuit breaker

States: **closed** (normal), **open** (skip the provider, use fallback), **half-open** (let a few probes through).

- Open when the error rate over a window crosses a threshold (for example 50% over 30 requests).
- Stay open for a cool-down; probe with a small share of traffic.
- Keep a separate breaker per provider and model, not one for everything.

## Rate limits and concurrency

| Mechanism | Purpose |
|-----------|---------|
| Token bucket per tenant and feature | Fair share; stops one caller from exhausting quota |
| Concurrency limit per model | Avoid self-inflicted 429s |
| Priority queues | Interactive before batch |
| Load shedding | Reject early with a clear error when overloaded |
| Client-side estimate of tokens per minute | Providers limit tokens as well as requests |

Respect `retry-after` and rate-limit headers; read them from responses rather than hard-coding limits.

## Streaming

- Send the first token to the user quickly; track time to first token separately from total time.
- Handle disconnects: the client can cancel; cancel the upstream request so you stop paying for tokens.
- Treat a stream that ends without a proper stop signal as failed.
- For structured outputs, buffer until the object is complete, or stream a text field and a separate final object.
- Never run a tool or side effect on a partial argument stream.

## Idempotency

- Generate an idempotency key per logical operation and pass it to downstream services.
- Store the result by key so a retry returns the same outcome instead of repeating a payment or email.
- Pure model calls are safe to retry; tool calls with side effects are not unless keyed.

## Hedged requests

For tail latency on read-only calls: send a second request after a delay near the p95, take the first answer, cancel the other. This costs extra tokens; use it only on cheap calls or critical paths and measure the gain.

## Degradation

When retries and fallbacks fail, return a defined degraded result: cached answer, shorter answer from a smaller model, non-AI path, or an honest error with a retry hint. Never return a made-up answer.

## Chaos tests

Test these before launch: provider returns 429 for five minutes; provider latency triples; a stream stops halfway; the primary model returns invalid JSON ten times in a row; the fallback model is also down. Each should produce a defined outcome and an alert.
