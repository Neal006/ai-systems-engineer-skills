# Tool Design

The model sees only the name, description and schema. If a human could not pick the right tool from those, neither can the model.

## Start from tasks

| Step | Action |
|------|--------|
| 1 | List the 5 to 10 jobs the agent must do |
| 2 | Write the steps a careful person would take for each job |
| 3 | Group steps into tools at the level of the job, not the API |
| 4 | Check overlap: two tools that could answer the same request will be confused |
| 5 | Check size: a tool that returns data the model rarely needs wastes context |

Example: instead of `get_customer`, `list_orders`, `get_order`, `get_shipment`, `get_refund_policy`, consider `lookup_order(order_id | email)` returning status, items, shipment and refund eligibility in one compact result, when that is the common job.

## How many tools

There is no fixed limit, but quality drops as the set grows and descriptions overlap. Practical guidance:

- Under about 20 well-separated tools usually works.
- Past that, route: a small first-stage choice (by domain) loads only that domain's tools.
- Use tool search or dynamic loading where the platform supports it.
- Measure selection accuracy on a task set when you add tools.

## Naming

| Good | Weak |
|------|------|
| `search_orders` | `orders` |
| `create_refund_request` | `post_v2_refunds` |
| `get_invoice_pdf_url` | `invoice` |

Use consistent verbs (`search`, `get`, `create`, `update`, `cancel`) and a common prefix for a service (`crm_search_contacts`) when several servers are combined.

## Descriptions

A good description answers:

1. What does it do, in one sentence?
2. When should the model use it?
3. When should it not (and what to use instead)?
4. What does it return?
5. Side effects and cost (read-only, writes, slow, rate-limited)?

Parameter descriptions give format, example, and source: "ISO date, e.g. 2026-03-01", "id from `find_customer`".

Edit descriptions like prompts: when the model errs, change the words and re-run the tool-use eval.

## Schemas

| Practice | Reason |
|----------|--------|
| Required versus optional is explicit | Prevents missing arguments |
| Enums for closed sets | Removes invalid values |
| Ranges and lengths | Bounds cost and risk |
| Flat objects over deep nesting | Models fill flat schemas more reliably |
| Separate arguments over free-form query strings | Allows validation |
| Ids instead of names where possible | Avoids ambiguity |
| Defaults for common cases | Fewer decisions |
| No parameters the model should never set (tenant, user) | Set them in code from the session |

Validate on the server even when the platform enforces the schema.

## Results

Return what the next step needs, no more.

```json
{
  "orders": [
    {"id": "ord_981", "status": "shipped", "placed": "2026-11-02", "total": "42.00 USD", "items": 3}
  ],
  "returned": 1,
  "has_more": false,
  "note": "Use get_order for line items."
}
```

| Practice | Reason |
|----------|--------|
| Human-readable fields over internal codes | The model reasons better with "shipped" than "ST_4" |
| Include ids for follow-up calls | Lets the model chain tools |
| Paginate and say how to get the next page | Avoids truncation surprises |
| Truncate long text with a marker and a way to read more | Protects context |
| Response-format option (concise or detailed) | The model chooses the cost |
| Strip noise (internal timestamps, nulls, HTML) | Saves tokens |
| Say "no results" explicitly, and suggest a change | Prevents loops |

## Errors

Errors are instructions for the next attempt.

| Weak | Better |
|------|--------|
| `400 Bad Request` | `Invalid date '12/3'. Use YYYY-MM-DD, for example 2026-03-12.` |
| `Not found` | `No customer with email a@b.com. Try find_customer with the full name, or ask the user.` |
| `Rate limited` | `Rate limit reached. Wait 20 seconds, then retry once.` |
| Stack trace | Short message plus an error code; keep the trace in logs |

Mark errors as errors (the `is_error` flag or equivalent) so the model does not read them as data. Distinguish: invalid input (fix and retry), not found (change approach), permission denied (stop and tell the user), transient (retry with a limit).

## Idempotency and side effects

- Every write accepts an idempotency key; repeating the call with the same key has no extra effect.
- Writes return the created object's id and the resulting state.
- Provide a dry-run or preview option for risky actions.
- Prefer "propose" tools (create a draft change) with a separate "apply" step that requires approval.

## Testing tools

| Test | What it checks |
|------|----------------|
| Unit tests | Logic, edge cases, error messages |
| Schema tests | Invalid inputs rejected; examples in descriptions validate |
| Contract tests | Output shape stays stable |
| Tool-use eval | For 30 to 100 realistic tasks: did the model choose the right tool, pass valid arguments, recover from errors, and finish? |
| Injection tests | Malicious text in results does not cause unsafe calls |
| Load tests | Latency and rate limits under concurrent runs |

Track selection accuracy, argument validity rate, calls per task and recovery rate. Re-run after every description change.
