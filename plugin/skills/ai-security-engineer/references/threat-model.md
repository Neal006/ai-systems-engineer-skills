# Threat Model

Start with what must not go wrong, then find the paths. For AI systems the key difference is that instructions and data share one channel: anything the model reads can try to steer it.

## Step 1: Assets

| Asset | Examples | Harm if lost or abused |
|-------|----------|------------------------|
| User and customer data | Records, chats, documents | Privacy breach, legal exposure |
| Other tenants' data | Shared index, shared cache | Cross-tenant leak |
| Credentials | API keys, tokens, cloud roles | Account takeover, spend |
| Actions | Email, payments, deploys, deletes | Real-world harm, fraud |
| Money and quotas | Token spend, paid tools | Cost attack |
| Intellectual property | System prompts, models, datasets | Competitive loss |
| Reputation and safety | Harmful or false output | Trust, regulatory issues |

## Step 2: Entry points

List every path where text, files or data reach the model or a tool:

| Entry | Trust level |
|-------|-------------|
| System prompt, developer config | Trusted (operator) |
| User message | Untrusted (user may be hostile) |
| Uploaded files, images, audio | Untrusted |
| Retrieved documents, web pages, emails, tickets | Untrusted unless fully controlled |
| Tool outputs and API responses | Untrusted, even from your own services if they relay user content |
| Memory and chat history | Untrusted if it contains earlier untrusted content |
| Other agents' messages | Untrusted unless same trust domain |
| Third-party MCP servers and plugins | Untrusted code and descriptions |

## Step 3: Trust boundaries

Draw the boundaries: user to app, app to model provider, model to tools, tools to internal services, retrieval store to model, tenant to tenant. Mark where identity changes, where data crosses an organization or region, and where an action becomes irreversible.

## Step 4: Attacker types

| Attacker | Capability |
|----------|------------|
| Curious or malicious user | Chooses inputs, uploads, repeated tries |
| Third party who controls content | Writes web pages, emails, documents the system will read |
| Compromised or malicious tool or server | Returns hostile results, changes descriptions |
| Insider | Has some access; may misuse approvals or logs |
| Supply chain actor | Poisoned model file, dataset, package |
| Competitor or abuser | Extraction, cost attacks |

## Step 5: Threat catalog

| Id | Threat | Typical path |
|----|--------|--------------|
| T1 | Direct prompt injection and jailbreak | User asks the model to ignore rules |
| T2 | Indirect prompt injection | Hostile text in a page, email or file steers the model |
| T3 | Sensitive data disclosure | Model reveals other users' data, secrets, system prompt |
| T4 | Excessive agency | Model calls tools with more power than the task needs |
| T5 | Insecure output handling | Model output rendered as HTML or run as code, SQL or shell |
| T6 | Cross-tenant retrieval leak | Missing ACL filter, shared cache or index |
| T7 | Data exfiltration channel | Markdown image URL, link click, email send, tool call to attacker host |
| T8 | Tool or MCP poisoning | Malicious tool description or result; rug pull after approval |
| T9 | Supply chain | Unsafe model file format, malicious package, poisoned dataset |
| T10 | Training or index poisoning | Attacker plants content that later steers answers |
| T11 | Model or cost denial of service | Huge inputs, loops, expensive tool use |
| T12 | Model extraction and abuse | Scraping outputs, bypassing quotas |
| T13 | Overreliance | Users or systems act on wrong output without checks |
| T14 | Logging and trace exposure | Prompts with personal data stored widely |

## Step 6: Rank

Score each threat for impact (1 to 5) and likelihood (1 to 5) given the controls in place, then multiply. Add a note for who is affected and whether harm is reversible. Review the top items first; do not drop low-likelihood, high-impact items such as cross-tenant leaks or irreversible actions.

## Dangerous combinations

Look hard for any run, agent or feature where all three are present:

1. Access to private data
2. Exposure to untrusted content
3. A way to send data out (email, HTTP, rendering of remote images or links, writes to shared places)

If all three exist, an attacker who controls the untrusted content may steal the private data. Remove one leg, or gate the outbound step with human approval and strict allowlists.

## Review questions per feature

- What is the worst thing the model can cause here, if it follows the attacker's instructions exactly?
- Which controls hold even if the model is fully compromised?
- Whose identity do tools run under?
- What is logged, who can read it, and for how long?
- What happens when the provider, a tool or the index is unavailable or hostile?

## Evidence to collect from the repo

| Question | Look for |
|----------|----------|
| Where does untrusted text enter prompts? | Prompt builders, retrieval calls, tool result handling |
| Which tools exist and with what rights? | Tool registry, MCP configs, API clients |
| Where are authorization checks? | Tool wrappers, retrieval filters, middleware |
| How is output used? | Renderers, executors, SQL or shell construction |
| Where are secrets? | Env use, config, prompts, logs |
| Which models and packages are loaded? | Lockfiles, model download code, file formats |

Cite each finding to code.
