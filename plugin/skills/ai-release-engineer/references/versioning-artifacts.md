# Versioning Artifacts

An AI system's behavior comes from more than code. If an artifact can change an answer, it needs a version, an owner and a place in the release record.

## Artifacts to version

| Artifact | Where it lives | Version scheme |
|----------|----------------|----------------|
| Prompt templates | Git (files), not strings in code | Semantic or date plus hash |
| Model id and settings | Config in Git or a registry | Provider dated id plus settings hash |
| Tool schemas and descriptions | Git | Semantic; breaking changes get a major bump |
| Retrieval index | Index registry or alias | Build id, source snapshot, embedding model id |
| Embedding model | Registry | Model id and dimensions |
| Datasets (eval, training) | Dataset store | Immutable versions with checksum |
| Judges and rubrics | Git | Version with calibration report |
| Guardrail rules and classifiers | Git or registry | Version with eval report |
| Fine-tuned weights and adapters | Model registry | Run id, base model, data version |
| Agent harness code | Git | Normal releases |

## Prompts as files

```text
prompts/
  support_answer/
    v14.md            # the prompt text with placeholders
    v14.meta.yaml     # model, settings, owner, eval run id, change note
    CHANGELOG.md
```

```yaml
# v14.meta.yaml
id: support_answer
version: 14
model: provider/model-2026-10-01      # dated id
settings: {temperature: 0.2, max_tokens: 600}
eval_run: 2026-12-18T09-12
owner: team-support-ai
change: "Added rule: cite policy id; abstain when no source"
```

Load prompts by id and version at runtime, and log both with every call. A deployment names the prompt version it uses; changing it is a deployment.

## Model pinning

| Practice | Reason |
|----------|--------|
| Use dated or snapshot model ids | Aliases move; behavior changes silently |
| Pin settings together with the model | Temperature and token limits change outcomes |
| Record provider and region | Data handling and behavior can differ |
| Track deprecation dates | Plan upgrades before forced migration |
| Keep a tested fallback model | Outage and deprecation insurance |

Create a calendar of known deprecation dates, and start an upgrade eval at least two months before each.

## Index and embedding versions

- Name indexes by build: `docs-2026-12-18-embv3`.
- Serve through an alias (`docs-live`) that you move after the eval passes.
- Keep the previous index for the rollback window.
- A new embedding model means a new index. Never mix embeddings from different models in one index.
- Record the source snapshot (document versions) with each build.

## Datasets and judges

- Datasets are immutable once released; changes make a new version with a changelog.
- A judge version includes the model, the prompt, settings and its calibration result.
- Every eval run lists the exact versions of dataset, grader, system and judge.

## Registry fields

A simple registry table is enough to start:

| Field | Example |
|-------|---------|
| artifact | prompt:support_answer |
| version | 14 |
| status | candidate, staging, production, retired |
| created_by, created_at | |
| source_commit | a1b2c3d |
| eval_run | Link to results |
| depends_on | model:provider/model-2026-10-01, index:docs-2026-12-18 |
| notes | |

Query it to answer "what was running when this answer was produced?" That question appears in every incident.

## Lineage per request

Each production request logs a release id mapping to all versions:

```json
{"request_id": "r_8f2", "release": "rel-2026-12-18.2",
 "prompt": "support_answer@14", "model": "provider/model-2026-10-01",
 "index": "docs-2026-12-18-embv3", "guardrails": "gr@9", "tools": "tools@5"}
```

## Change review

A review of a prompt or config change asks:

- What behavior should change, and which eval shows it?
- What could regress, and which slice would show it?
- Does it change cost or latency?
- Does it touch safety rules or data handling?
- How do we roll it back?

## Retirement

After the rollback window (for example 14 days), mark old versions retired. Keep the files and eval results for audit; remove old index data and weights according to storage and privacy rules.
