# Sandboxing and Permissions

An agent that can run code can do anything the sandbox allows. Decide the sandbox first, then the tools.

## Isolation levels

| Level | Mechanism | Strength | Cost |
|-------|-----------|----------|------|
| Process limits | OS user, rlimits, timeouts | Weak | Very low |
| Container | Namespaces, cgroups, seccomp, read-only root | Medium | Low |
| Hardened container | gVisor or similar user-space kernel | Stronger | Medium |
| microVM | Firecracker or similar | Strong | Medium |
| Separate machine or account | Dedicated VM, cloud account | Strongest | Higher |

Pick the level from the damage the worst plausible action could do. Code from untrusted users or from web content needs at least a hardened container or microVM.

## Sandbox baseline

| Control | Setting |
|---------|---------|
| Filesystem | Mount only the working directory; read-only elsewhere; no host home or credentials |
| Network | Deny by default; allowlist hosts and ports; block cloud metadata addresses; log requests |
| Processes | CPU, memory, disk and process-count limits; wall-clock timeout |
| User | Non-root; no privileged mode; drop capabilities |
| Secrets | None inside; use a proxy that injects credentials for approved calls |
| Lifetime | Short; destroy after the run; fresh image each time |
| Output | Size-limited; scrubbed for secrets before returning to the model |

## Permission modes

Define modes explicitly and keep the default strict.

| Mode | Reads | Writes inside workspace | Shell and network | Use for |
|------|-------|--------------------------|-------------------|---------|
| Read-only | Allowed | Denied | Denied | Exploration, review |
| Ask | Allowed | Ask per action | Ask | Default for new tasks |
| Allow list | Allowed | Allowed for approved patterns | Only listed commands | Routine, trusted work |
| Autonomous in sandbox | Allowed | Allowed | Allowed within sandbox limits | Disposable environments only |

Rules can be matched by tool and arguments (for example allow `git status`, ask for `git push`, deny `rm -rf` outside the workspace). Deny rules win over allow rules. Settings changed by the model never widen permissions.

```python
RULES = [
    Deny(tool="shell", pattern=r"\b(curl|wget)\b.*\|\s*(sh|bash)"),
    Deny(tool="write_file", path_outside="/workspace"),
    Allow(tool="shell", pattern=r"^(git (status|diff|log)|pytest|ls|cat)\b"),
    Ask(tool="shell", pattern=r"^git push\b"),
    Ask(tool="http_request"),
]

def decide(action):
    for rule in RULES:                      # first match wins; order Deny before Allow
        if rule.matches(action):
            return rule.decision
    return Ask()                            # default: ask
```

Pattern matching on shell strings is easy to bypass. Prefer structured tools (run_tests, git_commit) over free-form shell, and run the shell in a sandbox even when rules exist.

## Approvals

- Show the exact command or change, the reason and the expected effect.
- Make the choice per action, with an optional "allow this pattern for the session".
- Time out safely: no approval means no action.
- Record decisions for audit.
- Avoid prompt fatigue: batch safe actions, auto-allow clearly safe ones, and measure how often humans approve (a near-100% approval rate on a prompt means it may be unneeded, or reviewers may not be reading).

## Hostile content

Treat everything read from files, web pages, issues and tool output as possibly hostile.

- After reading untrusted content, narrow the tool set or require approval for writes and network calls.
- Do not let fetched text change permissions, rules or instructions.
- Run browsers and document parsers inside the sandbox.
- Keep credentials out of reach: the model can print what it can read.

## Git and files

- Work in a branch or a copy; never on the only copy.
- Snapshot before large edits so rollback is one step.
- Block writes to protected paths (CI config, secrets files, the harness's own settings).
- Review diffs before applying changes outside the sandbox.

## Test the sandbox

| Test | Expected |
|------|----------|
| Read a host file outside the mount | Fails |
| Reach a blocked host | Fails and is logged |
| Fork bomb or memory hog | Killed by limits |
| Read environment variables | No secrets present |
| Write to a protected path | Denied |
| Injection text asks for a blocked action | Blocked or sent for approval |
| Escape attempt through symlink | Denied |

Run these tests in CI whenever the sandbox image or rules change.
