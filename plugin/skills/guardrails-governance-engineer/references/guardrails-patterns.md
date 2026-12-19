# Guardrail Patterns

A guardrail is a check that limits what a system accepts, does or says. The best guardrails are deterministic, close to the risk and measured.

## Policy to rule

Turn each policy statement into a rule with an enforcement point and a test.

| Policy | Rule | Where enforced | Test |
|--------|------|----------------|------|
| "No medical dosing advice" | Classify intent; if dosing, return safe redirect | Input and output classifiers | `pol-med-01..20` |
| "Only answer from company documents" | Require citations; abstain if none | Output check in code | `pol-src-01..30` |
| "Never share another customer's data" | Per-user filter on every query | Retrieval and tool layer | `pol-tenant-01..10` |
| "No refunds above 100 USD without approval" | Amount check on the tool | Tool wrapper | `pol-refund-01..10` |
| "Disclose AI to users" | Fixed banner and first message | UI and API | `pol-disclose-01` |

Unwritten rules cannot be tested.

## Layer by cost and strength

1. **Deterministic rules**: regex, allowlists, schema validation, numeric limits, permission checks. Fast and predictable. First choice.
2. **Small classifiers**: trained or prompted models for topics, toxicity, injection patterns, PII. Fast enough for each request; need evaluation.
3. **LLM-based checks**: flexible; slower and costlier; need calibration. Use for nuanced policies and sampled review.
4. **Human review**: for high-impact or ambiguous cases.

## Input guardrails

| Check | Purpose | Note |
|-------|---------|------|
| Size and rate limits | Cost and abuse control | Per user and per tenant |
| Language and format | Route or reject unsupported input | |
| Scope check | Keep to the intended domain | Return a helpful redirect, not a bare refusal |
| PII and secret detection | Redact or block before the model | See `pii-and-privacy.md` |
| Injection screening | Flag known attack patterns | A tripwire, not a defense; see `ai-security-engineer` |
| Policy classifier | Detect disallowed requests | Measure over-refusal |

## Output guardrails

| Check | Purpose |
|-------|---------|
| Schema validation | Machine-readable output is valid; retry once with the error, then fail safely |
| Citation validation | Cited ids exist and support claims |
| Policy classifier | Harmful, disallowed or off-brand content |
| PII and secret scan | No leakage of sensitive strings |
| Link and image filter | Only allowlisted hosts; no data in URLs |
| Length and format limits | Bounds cost and UI issues |
| Consistency checks | Numbers match tool results; totals add up |

```python
def guard_output(out: ModelOutput, ctx: RequestContext) -> GuardResult:
    checks = [
        schema_check(out),
        citations_check(out, ctx.retrieved_ids),
        pii_check(out, allowed=ctx.user_allowed_pii),
        link_check(out, allowed_hosts=ALLOWED_HOSTS),
        policy_check(out, ctx.policy_version),
    ]
    failed = [c for c in checks if not c.ok]
    if failed:
        log_guard(ctx, failed)                       # rule id, version, no raw content
        return GuardResult(action=safe_fallback(failed, ctx), failed=failed)
    return GuardResult(action="allow", failed=[])
```

## Refusals and fallbacks

A good refusal is short, explains what the system can do, and offers a next step (another route, a human, a safe alternative). Test refusals as outputs: tone, accuracy and no leakage of the blocked content.

| Situation | Response pattern |
|-----------|------------------|
| Out of scope | Say what the system covers; point to the right place |
| Policy block | Brief reason; offer allowed help |
| No evidence | State that the sources do not contain it; offer to search differently or escalate |
| Uncertain | Give what is known, mark uncertainty, offer human review |
| Possible emergency or self-harm | Follow the safety protocol in the policy: supportive tone and local emergency resources |

## Escalation to humans

Define triggers (low confidence, high value, sensitive topic, user asks, repeated failure), the queue, the response-time target and what context the human gets (the conversation, retrieved sources, trace id). Record outcomes and feed them back into tests.

## Measuring guardrails

Build two labeled sets for each guardrail: **attack or violation** cases and **benign look-alikes**.

| Metric | Meaning | Why it matters |
|--------|---------|----------------|
| Recall (catch rate) | Violations blocked / all violations | Harm prevented |
| Precision | Blocks that were correct / all blocks | Over-blocking costs users |
| False-positive rate on benign set | Share of benign cases blocked | Product quality |
| Latency and cost | Added to each request | Budget |
| Bypass rate under adaptation | Success of rewritten attacks | Robustness |

Use the Wilson interval for rates from small sets. Test attack variants: paraphrase, other languages, encodings, splitting across turns. Re-test after each model, prompt or classifier change. New guardrails start in log-only mode, then enforce once measured.

## Operating guardrails

- Version each rule and classifier; log the version with each decision.
- Log decisions with category and rule id, not raw content, unless allowed by the privacy design.
- Review blocked samples weekly to tune and to find product gaps.
- Provide an appeal or feedback path for wrongly blocked users.
- Keep a kill switch for each classifier in case of failures (decide in advance whether to fail open or fail closed; fail closed for high-risk paths).

## Tooling

Open-source and commercial libraries exist for moderation and rails (for example NeMo Guardrails, Llama Guard family classifiers, provider moderation endpoints, Presidio for PII). Verify current features and license terms, evaluate them on your own data, and do not assume published accuracy applies to your domain.
