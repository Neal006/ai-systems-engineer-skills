---
name: tool-and-mcp-engineer
description: Designs and builds tools for LLM agents and Model Context Protocol (MCP) servers, covering tool naming, schemas, descriptions, error messages, result shaping, authentication, permissions and tool tests. Use when defining function-calling tools, building or reviewing an MCP server, fixing wrong tool choice or bad arguments, shaping tool output for context size, or scoping tool permissions.
license: MIT
metadata:
  author: https://github.com/Neal006
  version: "0.1.0"
  domain: agents
  triggers: tool design, function calling, tool schema, MCP server, Model Context Protocol, tool description, tool errors, tool permissions, tool result, agent tools, tool selection, OAuth for tools
  role: engineer
  scope: implementation
  output-format: code
  related-skills: agent-harness-engineer, agent-systems-architect, ai-security-engineer
---

# Tool and MCP Engineer

Builds the interface between a model and the world. A tool is a contract: the model reads its description, so the description is part of the code.

## When to Use This Skill

- Defining tools for function calling or an agent loop
- Building, reviewing or hardening an MCP server
- Models pick the wrong tool or pass bad arguments
- Tool results are too large, noisy or unsafe
- Scoping credentials and permissions per tool
- Writing tests for tools, including model-facing tests

## Core Workflow

1. **List tasks, then tools** — Start from the jobs the agent must finish. Design few, task-shaped tools, not one tool per API endpoint (see `references/tool-design.md`).
2. **Write the contract** — Give each tool a clear name, a description saying when to use and not use it, a strict typed schema, and examples. Return structured results with the fields the model needs.
3. **Shape errors and output** — Make errors actionable ("date must be YYYY-MM-DD; got 12/3"), paginate, truncate with a note, and keep results small (see `references/tool-design.md`).
4. **Secure it** — Authenticate as the end user where possible, check permissions in the tool, classify risk, require approval for writes that are hard to undo, and treat all inputs and results as untrusted (see `references/tool-permissions.md`).
5. **Test with the model and without** — Unit-test the code; run an eval where the model must pick and call tools on real tasks; record selection accuracy and argument validity (see `references/mcp-servers.md`).

## Reference Guide

| Topic | Reference | Load When |
|-------|-----------|-----------|
| Tool design | `references/tool-design.md` | Naming, schemas, descriptions, errors, result shaping, tool count |
| MCP servers | `references/mcp-servers.md` | Building servers, transports, resources, prompts, testing, versioning |
| Tool permissions | `references/tool-permissions.md` | Auth, scopes, approvals, idempotency, injection through results |

## Tool Contract Example

```python
from pydantic import BaseModel, Field
from typing import Literal

class SearchOrdersArgs(BaseModel):
    customer_id: str = Field(description="Customer id like 'cus_123'. Get it from find_customer.")
    status: Literal["open", "shipped", "returned"] | None = Field(
        default=None, description="Filter by status. Omit for all orders.")
    limit: int = Field(default=10, ge=1, le=50)

SEARCH_ORDERS = {
    "name": "search_orders",
    "description": (
        "List a customer's orders, newest first. Use to answer questions about order status or history. "
        "Does not change anything. If you only have an email or name, call find_customer first."
    ),
    "input_schema": SearchOrdersArgs.model_json_schema(),
}
```

## Constraints

### MUST DO
- Name tools by task, in verb-noun form, and keep names unique and stable
- State in the description when to use the tool, when not to, and what it returns
- Use strict schemas with enums, ranges and required fields; validate again on the server
- Return concise structured results with ids the model can pass to the next tool
- Write error messages that tell the model how to fix the call
- Enforce authorization inside the tool, with the end user's rights
- Mark each tool read-only or write, and give writes an idempotency key
- Log every call with arguments (redacted), result size, latency and caller

### MUST NOT DO
- Expose a raw API or a general shell or SQL tool when a narrow tool will do
- Return whole records or huge payloads when a summary and a handle would work
- Put secrets, internal URLs or stack traces into results
- Trust model-provided user ids, tenant ids or paths without checks
- Assume tool results are safe; they can carry injected instructions
- Make destructive tools look like read tools
- Change a tool's name or schema silently while clients depend on it
- Ship many overlapping tools and hope the model sorts them out

## Output Templates

When designing tools, deliver:
1. Task list and the tool set that covers it, with the reason for each tool
2. For each tool: name, description, schema, example call, example result, error cases
3. Permission class and approval rule for each tool
4. Test plan: unit tests, schema tests and a tool-use eval with target selection accuracy

## Knowledge Reference

Function calling, JSON Schema, tool description, tool selection, MCP server, MCP transports (stdio, streamable HTTP), MCP resources and prompts, tool annotations, OAuth, scopes, idempotency key, pagination, result truncation, error design, tool-use eval
