# Pattern Ladder

Choose the lowest rung whose **measured** quality meets the brief. Each rung adds cost, latency, failure modes and eval burden. "Measured" means an eval run on realistic inputs, not a demo.

## How to climb

1. Build or find the non-AI baseline (rung 0). Record its metric.
2. Run the lowest AI rung against the eval set. Record metric, p95 latency, cost per request.
3. Cluster the failures. Name the cause of each cluster.
4. Climb only if a cluster's cause is something the next rung fixes. Write the evidence in the ADR.
5. Re-run the same eval after climbing. If the metric did not move, descend again.

## Rung details

| Rung | Good enough when | Signals to move up | Extra cost to pay |
|------|------------------|--------------------|-------------------|
| 0 Rules/search/SQL | Inputs are structured, rules are stable, or exact match is required | Long tail of phrasing, free text, fuzzy intent | None |
| 1 Single prompt | Classification, rewriting, short extraction, summaries with stable format | Format drift, missed fields, inconsistent labels | Prompt eval set |
| 2 Prompt + schema + validation | Machine-consumed output | Dependent steps, long inputs, mixed subtasks | Validator, repair loop |
| 3 Fixed workflow | Steps are known in advance: extract, then verify, then format | Needs outside facts; branch logic changes per input | More calls, step-level evals |
| 4 Retrieval | Answers depend on private, fresh or large corpora | Needs side effects or multi-hop lookups | Ingestion, index, ACLs, retrieval evals |
| 5 Tool use, fixed flow | One or two known tool calls per request | Order or choice of tools depends on intermediate results | Tool schemas, permissions, tool evals |
| 6 Agent loop | Open-ended tasks, unknown step count, recovery from errors | Loops, cost blowups, flaky trajectories | Budgets, sandbox, trajectory evals, HITL |
| 7 Adapted model | Stable task, enough data, prompting plateaued, or cost and latency demand a smaller model | Data drift, new tasks | Data pipeline, training, regression evals, hosting |

## Workflows versus agents

- A **workflow** has control flow written in code. The model fills in steps. Easier to test, cache and bound.
- An **agent** lets the model choose the next step in a loop. Use it only when the path cannot be written in code.
- Anthropic's "Building effective agents" (https://www.anthropic.com/engineering/building-effective-agents) describes this split and the common workflow shapes: prompt chaining, routing, parallelization, orchestrator-workers, evaluator-optimizer. Read the current text before citing details.

## Choosing between RAG, long context and fine-tuning

| Need | Prefer | Why |
|------|--------|-----|
| Fresh or frequently changing facts | RAG | Update the index, not the model |
| Per-user or per-tenant facts with access control | RAG with ACL filters | Models cannot enforce permissions |
| Small, stable corpus that fits in context | Long context with prompt caching | Simpler than an index |
| Consistent tone, format or domain behavior | Prompting first, then fine-tune | Behavior, not knowledge |
| Cheaper or faster at the same quality | Distill into a smaller model | Needs a strong teacher and an eval |
| Citations and provenance required | RAG | Source chunks give the evidence trail |

Fine-tuning for facts is the usual mistake: facts drift, cannot be revoked per user, and are hard to audit.

## Anti-patterns

- **Agent-first design.** The demo works, then cost and variance appear. Start at a workflow.
- **Framework-first design.** Picking an orchestration framework before knowing the control flow.
- **Vector store by reflex.** Corpus of 200 short documents with a keyword search that already hits recall target.
- **Prompt as spaghetti.** One 3,000-token prompt doing five jobs. Split into steps that can be evaluated separately.
- **Fine-tune to fix a prompt bug.** Check eval cases for ambiguous labels before spending on training.
- **Skipping rung 0.** If the baseline is within noise of the model, ship the baseline.

## Eval implications by rung

| Rung | What the eval must cover |
|------|--------------------------|
| 0 | Baseline metric on the same inputs, so later rungs have something to beat |
| 1 to 2 | Output quality, format validity rate, refusal and edge inputs |
| 3 | Each step alone and the whole chain; error propagation between steps |
| 4 | Retrieval (recall, precision) and generation (faithfulness, abstention) separately |
| 5 | Tool selection accuracy, argument validity, error recovery |
| 6 | Task success, trajectory length, cost per task, safety under adversarial input |
| 7 | Gain over the best prompted baseline, regressions on held-out and general tasks |

## Decision record fields

Record for each climb: rung before and after, eval metric before and after with sample size, failure cluster that justified it, added cost and latency, added failure modes, and the rollback to the previous rung.

## Worked example of one climb

Task: answer questions about internal HR policy. The rung 1 prompt with the policy text pasted in scores 71% on 200 questions. The policy set is 600 pages, so it does not fit in context.

1. Failure clusters from the traces: 62% of misses say "not covered" when the policy exists. The cause is missing context, not poor reasoning.
2. That points to rung 4 (retrieval). Rungs 5 to 7 do not address missing context.
3. After adding retrieval, the score is 84% (interval 79 to 89). Faithfulness and abstention are measured separately.
4. Record the climb: rung 1 to 4, +13 points, added cost of an index and one extra call, new failure modes (stale pages, access control), rollback is the rung 1 prompt with the most-asked pages pasted in.

## Common mistakes when climbing

- Climbing because the next rung is more interesting, with no failure cluster to point at.
- Comparing the new rung with a weak version of the old one. Give the lower rung the same tuning effort first.
- Counting the build effort and the running cost of the new rung as zero.
