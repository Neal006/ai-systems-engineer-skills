# Structured Outputs and Versioning

## Structured output options

| Method | Strength | Weakness |
|--------|----------|----------|
| Prompt asks for JSON | Works anywhere | Invalid output possible; needs a validator and repair |
| JSON mode | Valid JSON syntax | Does not enforce your schema |
| Schema-constrained output (provider feature) | Syntax and schema enforced | Provider-specific; some schema features unsupported; check current docs |
| Tool or function call with a schema | Arguments follow a schema; widely supported | Model may choose not to call; validate anyway |
| Grammar or constrained decoding (self-hosted) | Strong guarantees | Needs an inference stack that supports it; can reduce quality if the grammar is tight |

Even when a provider guarantees the schema, validate the **meaning**: values in range, ids that exist, dates in order.

## Schema design

```python
from typing import Literal
from pydantic import BaseModel, Field

class TicketTriage(BaseModel):
    category: Literal["billing", "bug", "feature_request", "account", "other"]
    urgent: bool
    reason: str = Field(max_length=200, description="Quote the words that decided the category")
    confidence_note: str | None = Field(default=None, description="Only if the input was ambiguous")
```

| Rule | Why |
|------|-----|
| Use enums for closed sets | Fewer invalid values |
| Put the reason before or beside the decision when quality improves | Reasoning fields can help; test it |
| Keep schemas flat and small | Deep or large schemas fail more |
| Name fields for meaning | The model reads names as instructions |
| Add descriptions for tricky fields | They steer behavior |
| Allow null or "unknown" | Avoids forced guesses |
| Cap string lengths and array sizes | Bounds cost and breakage |

## Validate and repair

```python
def parse_with_repair(call_model, raw, schema, max_repairs=1):
    for attempt in range(max_repairs + 1):
        try:
            return schema.model_validate_json(raw)
        except Exception as err:
            if attempt == max_repairs:
                raise
            raw = call_model(f"Fix this JSON to match the schema. Errors: {err}\n{raw}")
```

- Count repairs. A rising repair rate signals prompt or model drift.
- After the last repair, fall back (default value, human queue); do not loop.
- Log the invalid raw output for the eval set.

## Business-rule validation

After schema validation, check rules the schema cannot express: totals add up, referenced ids exist, dates are consistent, citations point to supplied sources, no forbidden content. Failing these is a quality failure to measure, not an exception to swallow.

## Prompt files

```
prompts/
  triage/
    system.v7.md          # text with {{variables}}
    schema.v3.json        # output schema
    examples.v4.jsonl     # few-shot examples
    meta.yaml             # id, owner, model targets, eval results
```

```yaml
id: triage-system
version: 7
owner: support-ai
models: [primary-model-snapshot, fallback-model-snapshot]
eval:
  dataset: evals/triage/v5
  run: 2026-11-20T10:02Z
  f1_macro: 0.91   # only from a real run
  n: 412
changed: "Define 'urgent' with three explicit conditions"
```

Rules: no prompt text inline in application code beyond a short string; load by id and version; keep variable names stable across versions.

## Prompt registry

| Capability | Why |
|------------|-----|
| Immutable versions | Reproduce any past run |
| Owner and reviewers | Accountability |
| Eval results attached | Evidence travels with the artifact |
| Environments (dev, staging, prod) pointing at versions | Promotion without redeploy |
| Diff view | Review wording changes |
| Audit log | Who changed what, when |

A directory in git with CI checks is enough to start. Use a registry service when many teams share prompts.

## Release gates

1. Unit checks: template renders, variables resolved, token budget respected.
2. Eval suite: no regression beyond the agreed margin on any protected slice.
3. Safety suite: injection and policy cases pass.
4. Canary: a small share of traffic or shadow mode; compare online metrics.
5. Promotion by changing a pointer; rollback by changing it back.

## Migration between models

- Freeze the eval set and judge.
- Run the old prompt on the new model first; record the drop.
- Adjust the prompt for the new model in small steps; avoid big rewrites.
- Compare cost, latency and failure clusters, not only the headline score.
- Keep the old pair deployable until the new pair has run in production for a while.

## Common mistakes

- Prompt text scattered across the codebase
- Hot-editing a production prompt in a dashboard with no review
- No record of which prompt version produced a given output
- Treating schema validity as correctness
- Different schemas for the prompt and the validator that drift apart (generate the prompt's schema from the validator)
