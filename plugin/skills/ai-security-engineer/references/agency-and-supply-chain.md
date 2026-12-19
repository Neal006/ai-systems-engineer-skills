# Agency and Supply Chain

## Excessive agency

An AI system has excessive agency when it can do more than its task needs, through too many tools, too much permission or too little oversight.

| Cause | Example | Fix |
|-------|---------|-----|
| Too much functionality | A support bot has a general shell tool | Replace with narrow tools |
| Too much permission | The tool uses an admin database role | Run as the end user with a read-only role |
| Too much autonomy | Writes happen without approval | Approval by risk class |
| Open-ended tools | `http_request(url)`, `run_sql(query)` | Task-shaped tools with allowlists and parameters |
| Long-lived credentials | Shared static keys in the agent | Short-lived, scoped tokens per user and task |

### Review procedure for each tool

1. Name the tool, its owner and its side effects.
2. Identify the credential it uses and that credential's full power.
3. List the worst effect with hostile arguments.
4. Check authorization in the tool code (user, tenant, resource).
5. Check limits: rate, size, count, spend, time.
6. Check approvals for writes that are hard to undo.
7. Check logging and that logs contain no secrets.
8. Check idempotency and undo options.

Flag any tool where "hostile arguments" lead to a Critical or High outcome without a gate.

## Confused deputy

The model acts with the system's authority on behalf of someone with less. Look for:

- Tools that use a service account instead of the user's identity
- User or tenant ids accepted from model arguments
- Retrieval without per-user filtering
- Shared caches keyed without tenant or user

Fix by carrying the authenticated identity through the whole call chain and enforcing it at the data layer.

## MCP and plugin risks

| Risk | Description | Control |
|------|-------------|---------|
| Tool poisoning | Malicious instructions inside a tool's description | Review descriptions; pin versions; diff on update |
| Rug pull | A trusted server later changes its tools or behavior | Pin and hash; alert on changes; re-approve |
| Tool shadowing | A server's description steers the model's use of other servers' tools | Isolate servers; limit cross-server context |
| Over-broad OAuth scopes | One token grants far more than needed | Minimal scopes; per-server tokens |
| Local server with user rights | stdio server reads the home directory | Sandbox or container; restrict mounts |
| Token passthrough | Server forwards client tokens to other services | Validate token audience; use separate tokens |
| Data aggregation | A server that reads private data and one that can send externally are both enabled | Gate the combination |

Review each server's source (or vendor assurance), network behavior and update process before connecting. Prefer first-party or audited servers for sensitive systems.

## Cost and denial of service

| Attack | Control |
|--------|---------|
| Huge inputs | Input token limits; file size limits |
| Loops and recursion | Step caps; repeat detection |
| Expensive tool use | Per-tool and per-user quotas |
| Many parallel requests | Rate limits; concurrency caps; queue limits |
| Output flooding | Max output tokens |
| Free-tier abuse | Account verification; budgets per account |

Alert on spend rate per user and tenant.

## Model supply chain

| Item | Risk | Control |
|------|------|---------|
| Model files | Pickle-based formats can execute code on load | Use safetensors or other safe formats; scan; never load untrusted pickle files |
| Model source | Tampered or impersonated model repository | Pin revision and hash; verify publisher; mirror internally |
| Model license | Use restrictions | Record and review |
| Adapters and merges | Hidden behavior | Evaluate with a safety suite; test for backdoor triggers where feasible |
| Provider changes | Behavior shifts | Pin dated ids; canary evals |
| Provider data handling | Prompts retained or used for training | Contract terms; zero-retention options; regional endpoints |

## Data and index supply chain

| Item | Risk | Control |
|------|------|---------|
| Training or tuning data | Poisoning, leaked private data | Provenance, filters, held-out checks, leakage tests |
| Retrieval corpus | Attacker plants content that later steers answers | Source allowlists; review of new sources; access control on write paths; quarantine flagged documents |
| Embeddings and vector store | Cross-tenant leak, inversion of embeddings to text | Tenant isolation; access control; treat embeddings as sensitive |
| Synthetic data generators | Passing along bias or errors | Audit samples |

## Software dependencies

- Pin and lock dependencies; use an automated vulnerability scanner.
- Watch for typo-squatted packages with names similar to AI libraries.
- Review post-install scripts and unusual network calls in new packages.
- Keep inference servers, drivers and container images patched.
- Generate an SBOM (software bill of materials) for releases.

## Secrets

- Search code, prompts, configs and notebooks for keys and tokens; redact in the report.
- Check that secrets are not in prompts, tool results, traces or error messages.
- Prefer short-lived credentials and per-service identities.
- Rotate after any suspected exposure.

## Reporting format for a finding

```markdown
### F-03 High: Retrieval ignores tenant filter in fallback path
Evidence: app/rag/search.py::fallback_search (no filter argument)
Attack path: user in tenant A asks a rare question; vector search returns no hits; fallback search queries the shared index without a filter and returns tenant B chunks.
Fix: pass the filter to every search call; add a test with two tenants that covers the fallback path.
Verify: test_tenant_isolation_fallback fails before the fix and passes after.
```

State what was not reviewed (for example, infrastructure, provider internals, mobile clients).
