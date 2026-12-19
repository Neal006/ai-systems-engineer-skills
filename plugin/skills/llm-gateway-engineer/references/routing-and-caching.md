# Routing and Caching

Routing picks which model handles a request. Caching avoids repeating work. Both save money and latency, and both can silently hurt quality. Evaluate each as a change.

## Model policy table

Keep routing as data, not code, so it can change without a deploy and be reviewed.

```yaml
tasks:
  triage:
    primary: small-model-snapshot
    fallbacks: [medium-model-snapshot]
    max_output_tokens: 300
    timeout_s: 8
  contract_review:
    primary: large-model-snapshot
    fallbacks: [other-provider-large-snapshot]
    max_output_tokens: 3000
    timeout_s: 60
budgets:
  per_request_usd: 0.20
  per_tenant_daily_usd: 50
```

Each route entry links to the eval run that qualified it for that task.

## Routing strategies

| Strategy | How it works | Use when | Risk |
|----------|--------------|----------|------|
| Static by task | One model per task | Tasks are distinct and stable | Overpaying on easy inputs |
| Rules | Route by length, language, tenant tier, keywords | Clear signals exist | Rule drift |
| Cascade | Try the cheap model; escalate if a check fails | A reliable cheap check exists (validator, confidence signal) | Two calls on hard inputs; bad check lets errors through |
| Classifier router | Small model or classifier picks the route | Wide variety of difficulty | Router mistakes; extra latency |
| Ensemble or vote | Several models, pick consensus | High stakes, low volume | Cost |
| Provider failover | Same model class from another provider | Availability matters | Behavior differs; re-evaluate prompts |

Measure the cascade as a whole: quality, cost per request, p95 latency, escalation rate. A cascade that escalates 80% of the time costs more than the big model alone.

## Fallback testing

- Run the full eval on every fallback route and record the score next to the primary's.
- Define the acceptable quality drop for degraded mode; show it to the product owner.
- Alert when fallback share exceeds a threshold; sustained fallback means the primary is unhealthy or misconfigured.
- Practice failover in staging with a flag that forces the fallback.

## Caching layers

| Layer | Key | Saves | Risks |
|-------|-----|-------|-------|
| Provider prompt cache | Prefix of the prompt | Input-token cost and time on repeated prefixes | Needs stable prefixes; rules differ by provider |
| Exact response cache | Hash of model, params, full prompt | Whole call | Stale answers; must include prompt version and tenant |
| Embedding cache | Hash of text and embedding model | Embedding calls | Model version changes |
| Retrieval cache | Query and index version | Search time | Stale results after reindex |
| Semantic cache | Embedding similarity of the request | Calls for near-duplicate questions | Wrong hits; privacy leaks across users |
| Tool result cache | Tool name and arguments | Slow or paid tools | Staleness; side-effect tools must not be cached |

## Exact-match cache key

```python
import hashlib, json

def cache_key(req, prompt_version: str, model: str) -> str:
    payload = {
        "tenant": req.tenant_id,           # isolation
        "model": model,
        "prompt_version": prompt_version,
        "messages": req.messages,
        "params": {"temperature": req.temperature, "max_tokens": req.max_output_tokens},
    }
    return hashlib.sha256(json.dumps(payload, sort_keys=True).encode()).hexdigest()
```

Cache only when the output is meant to be repeatable (temperature low, no live data). Set a TTL tied to how fast the truth changes.

## Semantic cache guidance

1. Start without it. Measure how many requests are near-duplicates.
2. Use a high similarity threshold and per-tenant partitions.
3. Sample hits and have a judge or humans check that the cached answer fits the new question; track the wrong-hit rate.
4. Exclude personal, time-sensitive and action-taking requests.
5. Keep the cached entry's prompt version and invalidate on change.

## Prompt-cache friendly layout

- Static system text, tools and examples first; user and retrieved text last.
- Avoid timestamps or random ids near the start.
- Keep the tool list stable and ordered.
- Measure cache hit rate and cost per request; log cached versus uncached input tokens.

## Invalidation

| Event | Invalidate |
|-------|-----------|
| Prompt version change | Response cache for that task |
| Model snapshot change | All entries for that model |
| Index rebuild | Retrieval cache and any answer cache that depended on it |
| Policy or data change | Entries for affected tenants |

Include versions in keys so invalidation is automatic rather than manual.

## Anti-patterns

- A global cache with no tenant in the key
- Caching responses that contain personal data without a retention rule
- Caching the output of an agent run that took actions
- Routing by a model's self-reported confidence without calibration
- Changing route tables with no eval and no rollback
