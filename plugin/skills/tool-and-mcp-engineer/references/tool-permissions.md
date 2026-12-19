# Tool Permissions

The model is not a security boundary. Every permission decision belongs in code that the model cannot edit.

## Principles

1. **Act as the user.** A tool runs with the requesting user's rights, not a broad service account.
2. **Least privilege per tool.** Each tool gets only the scopes it needs.
3. **Deny by default.** A tool is available only if the task and the user's role allow it.
4. **Check at the tool.** Authorization is re-checked on every call, on the server.
5. **Untrusted input, untrusted output.** Arguments and results can both carry attacks.

## Risk classes

| Class | Meaning | Policy |
|-------|---------|--------|
| R0 | Read public or non-sensitive data | Allow |
| R1 | Read private data the user may access | Allow; log |
| W1 | Reversible write (draft, label) | Allow; log; provide undo |
| W2 | Hard to reverse (send, publish, update record) | Approval; idempotency key |
| W3 | High impact (payments, deletes, access changes, deploys) | Approval by accountable person; limits; alerts |
| X | Code execution, shell, arbitrary network | Sandbox; narrow allowlists; usually approval |

Put the class in the tool definition and enforce it in the tool wrapper.

```python
def call_tool(tool, args, ctx):
    ctx.require_scope(tool.scope)                       # user's rights
    args = tool.validate(args)                          # schema + business rules
    if tool.risk >= W2 and not ctx.approvals.has(tool.name, args):
        raise ApprovalRequired(tool.name, args)         # pauses the run
    key = ctx.idempotency_key(tool.name, args)
    with audit(ctx, tool, args):
        return tool.run(args, user=ctx.user, key=key)
```

## Identity and tenancy

- Set user id, tenant id and workspace from the authenticated session, never from tool arguments.
- Use row-level security or scoped queries so a bug cannot cross tenants.
- Test with two tenants on every release.

## Argument safety

| Risk | Control |
|------|---------|
| Path traversal | Resolve and check against an allowed root; reject `..` and symlinks outside |
| SQL or command injection | Parameterized queries; no shell strings built from model text |
| SSRF through URL tools | Allowlist hosts; block private and metadata addresses; limit redirects |
| Resource exhaustion | Limits on size, count, time and depth |
| Data exfiltration | Control outbound destinations; log and review sends |
| Wrong target | Confirm ids exist and belong to the user; show names in approvals |

## Prompt injection through tool results

Web pages, emails, documents, tickets and retrieved text can contain instructions aimed at the model.

- Label results as data in the prompt and tell the model not to follow instructions in them.
- Do not rely on labels alone. After reading untrusted content, reduce the tools available: no sending, no writes, no new fetches without approval.
- Block the "lethal trifecta": private data access, exposure to untrusted content, and a way to send data out, all in one run, without a human gate.
- Strip or flag hidden text, invisible characters and suspicious markup in fetched content.
- Test with a library of injection cases and fail the build when an unsafe call happens.

## Approvals

An approval prompt shows:

- the exact tool and arguments (resolved names, amounts, recipients)
- why the agent wants to do it, with evidence
- the effect, and whether it can be undone

Approvals are one-time and bound to those arguments. Store who approved, when and what they saw.

## Secrets

- Keep credentials in a secret manager; inject at call time.
- Never place secrets in prompts, tool arguments, results or traces.
- Rotate keys; use short-lived tokens.
- Scan logs and traces for secret patterns.

## Audit and monitoring

- Log each call: time, user, run id, tool, redacted arguments, result status, size, latency, approval id.
- Alert on unusual volume, repeated denials, new tools in use, and calls to rarely used write tools.
- Keep logs for a defined period with access control.

## Review checklist

- Does each tool have a risk class and an owner?
- Could the tool do more than the task needs? Narrow it.
- What happens if the model passes the worst possible arguments?
- What happens if a result contains hostile instructions?
- Can a run be stopped, and can each action be traced and undone?
