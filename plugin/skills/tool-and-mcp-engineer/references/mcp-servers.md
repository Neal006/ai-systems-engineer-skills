# MCP Servers

The **Model Context Protocol (MCP)** is an open protocol that lets an AI application (the client or host) connect to servers that offer tools, resources and prompts. Write one server and many clients can use it. Check the current specification at modelcontextprotocol.io before building, because details change.

## What a server offers

| Primitive | Controlled by | Purpose | Example |
|-----------|---------------|---------|---------|
| Tools | The model | Actions the model can call | `search_tickets`, `create_issue` |
| Resources | The application | Data the client can read and attach | A file, a database row, a schema |
| Prompts | The user | Reusable prompt templates | "Summarize this incident" |

Use tools for actions, resources for context a user or client chooses, and prompts for user-invoked workflows.

## Transports

| Transport | Use when | Notes |
|-----------|----------|-------|
| stdio | Local server started by the client | Simple; runs with the user's rights; never write logs to stdout |
| Streamable HTTP | Remote or shared server | Needs authentication, TLS and rate limits |

Prefer a remote server with OAuth for shared services and a local stdio server for user-machine access.

## Minimal server (Python SDK)

```python
from mcp.server.fastmcp import FastMCP

mcp = FastMCP("ticket-tools")

@mcp.tool()
def search_tickets(query: str, status: str = "open", limit: int = 10) -> dict:
    """Search support tickets by text. Use for questions about existing tickets.
    Returns id, title, status and updated date. Read-only.
    status: 'open' or 'closed'."""
    if status not in {"open", "closed"}:
        raise ValueError("status must be 'open' or 'closed'")
    rows = tickets.search(query, status=status, limit=min(limit, 25))
    return {"tickets": rows, "returned": len(rows)}

if __name__ == "__main__":
    mcp.run()          # stdio by default
```

SDK names and options change between versions; confirm against the SDK you install.

## Tool annotations

Servers can describe tool behavior with hints such as read-only, destructive, idempotent and open-world. Clients may use hints for approval prompts, but hints from an untrusted server are not guarantees. Never rely on annotations for security.

## Design rules for servers

1. Narrow, task-shaped tools; avoid exposing a whole API.
2. Stable names and versioned schemas; announce changes.
3. Read the end user's identity from the connection, never from tool arguments.
4. Return compact results and support pagination.
5. Provide server instructions that explain how tools fit together.
6. Handle cancellation and time limits.
7. Log to stderr or a log service, not to the protocol stream.
8. Keep secrets in the server's environment, never in results.

## Authentication

| Case | Approach |
|------|----------|
| Local stdio | Inherit user credentials from the environment, with least privilege |
| Remote, per user | OAuth 2.1 with PKCE as described in the MCP authorization spec; tokens scoped to the server; short lifetimes |
| Service to service | Workload identity or signed tokens; no shared static keys |
| Third-party APIs behind the server | Per-user tokens stored encrypted; never pass the client's token to another service |

Validate the audience of tokens, apply scopes per tool, and refuse tokens issued for other servers.

## Security checklist for using other people's servers

- Treat tool descriptions and results as untrusted text; a malicious server can include instructions (tool poisoning).
- Review a server's code and tool list before connecting; pin versions; watch for changes in descriptions after approval.
- Run local servers with limited filesystem and network access (container or sandbox).
- Show the user which tools are enabled and require approval for writes.
- Avoid combining a server that reads private data with one that can send data out without a gate.
- Keep an allowlist of servers per environment.

## Testing

| Layer | Method |
|-------|--------|
| Protocol | MCP Inspector or SDK test client: list tools, call each, check errors |
| Unit | Test tool functions directly |
| Schema | Generate calls from schemas; invalid input is rejected |
| Model | Tool-use eval with at least two different models and clients |
| Security | Auth tests (no token, wrong audience, wrong user), injection tests, path and SQL escape tests |
| Operations | Load, timeout and restart tests |

## Versioning and rollout

- Follow semantic versioning for the server; treat tool renames and schema changes as breaking.
- Keep old tool names as aliases for one release when possible.
- Publish a changelog of tool descriptions, since description edits change model behavior.
- Run the tool-use eval before releasing description changes.
- Provide a health endpoint and structured logs; alert on error rate and latency.
