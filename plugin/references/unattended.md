# Unattended Rules

How the workflow commands behave when nobody is there to answer: a scheduled run, a headless run, or a session where the owner said they would be away. The rules keep a run from guessing on decisions that cannot be undone.

## Which mode applies

| Situation | Mode |
|-----------|------|
| The owner is in the session and `AskUserQuestion` is available | Attended |
| The prompt says the run is unattended, or the session is headless | Unattended |
| `AskUserQuestion` is unavailable and nothing says the run is unattended | Wrong session: take the stop below |

**The wrong-session stop.** If you cannot ask and were not told the run is unattended, do not switch to unattended behavior. Run the command's steps up to the first one that needs the owner, write nothing from that step on, and end with `BLOCKED: <command> needs an attended session`. Tell the owner to start a normal session and rerun the command.

## No self-scheduling

In every mode, commands never schedule wakeups, loops, cron jobs or remote triggers. A step that waits for something (CI, a reviewer, a long eval) ends the turn and tells the owner what to rerun and when.

## Two kinds of command

| Kind | Commands | Unattended behavior |
|------|----------|---------------------|
| Evidence commands | `intake`, `eval:create`, `build:execute`, `review:run`, `review:redteam`, `operate:incident` (diagnosis only) | Run with the rules below |
| Decision commands | `scope:create` approval, `design:create` approval, `ship:check` sign-off | Prepare everything, write nothing that approves or ships, end with `BLOCKED:` |

Writing a draft file under the working tree is allowed when unattended. Approving, merging, deploying, sending messages, spending money and changing production are never done unattended.

## Rules when unattended

1. **Take the most reasonable reading** of the request. Write it as the first line of the output: `Reading: <what you assumed>`.
2. **Record open questions** in the output under `Open questions:` instead of asking.
3. **Stop on an irreversible fork.** If a choice cannot be undone and could reasonably go either way, prepare the options and end with `BLOCKED: <decision needed>`.
4. **Respect limits.** Stay inside the step, time and spend limits in the brief. At a limit, save state and end with `BLOCKED: budget reached`.
5. **Never touch production.** No deploys, no live data writes, no sending messages to people.
6. **Never widen scope.** Do only what the command says.
7. **End with a status line** the owner can scan: `DONE`, `PARTIAL: <what remains>` or `BLOCKED: <reason>`.

## BLOCKED lines

A `BLOCKED:` line is the last line of the run output and says what is needed and from whom. Examples:

```text
BLOCKED: scope:create needs the owner to choose the risk tier (options in scope/brief.md)
BLOCKED: build:execute stopped after 3 failed iterations on change C-014 (see build/C-014/log.md)
BLOCKED: ship:check cannot sign off; guardrail metric injection_blocked 0.94 < 0.98
```

## Agents under unattended runs

Agents never ask the owner anything, never start other agents, write only the file the brief names, and end their report with `Skills loaded: <names, or none>`. When a procedure says to stop and confirm, the agent returns what it would have shown and stops; the command decides.
