# Memory and Long Tasks

Long tasks fail from lost state, repeated work and silent drift. Durable state and external checks fix most of it.

## Checkpoints

Save a checkpoint after every tool result:

| Field | Purpose |
|-------|---------|
| Run id, schema version | Resume across deploys |
| Goal, constraints | Never lose the task |
| Plan and status of each item | Progress tracking |
| Step log (action, args hash, result ref) | Replay and repeat detection |
| Side effects done (with idempotency keys) | Prevent repeating them |
| Budget used | Enforce limits across restarts |
| Pending approval | Resume at the right point |

```python
def resume(run_id):
    state = store.load(run_id)
    for step in state.steps:
        if step.side_effect and not step.confirmed:
            step.confirmed = tools.check_effect(step)        # ask the world, do not redo blindly
    return state
```

On restart, check whether an in-flight side effect happened before running it again. Idempotency keys make a repeat safe; effect checks make it correct.

## Durable execution

For tasks lasting hours or days, use a workflow engine or a job queue with retries, timers and persistent state. Keep each activity small and idempotent. Put approvals as waiting states with timeouts.

## Progress files

For coding and research agents, a plain file in the workspace works well:

```markdown
# progress.md
## Goal
Migrate billing module to the new API.

## Plan
- [x] Inventory call sites (12 found)
- [x] Add adapter with tests
- [ ] Migrate call sites 1-6
- [ ] Migrate call sites 7-12
- [ ] Remove old client

## Notes
- Test command: pytest tests/billing -q
- Do not touch legacy/ (owner: payments team)

## Last step
Migrated sites 1-3; tests pass. Next: site 4.
```

Rules: the agent updates it after each milestone; the harness loads it at the start of each session; humans can read and edit it. A fresh context plus the progress file should be enough to continue.

## Verification loops

| Check | Example |
|-------|---------|
| Run tests or linters | Code changes only count if tests pass |
| Read back state | After "create ticket", fetch it and compare |
| Independent verifier | A separate call or agent with the task spec and the evidence, not the agent's story |
| Invariant checks | Totals match, no duplicate ids, schema valid |
| Human sample review | Review a sample of runs weekly |

"Done" is a status the harness assigns after checks pass.

## Memory stores

| Type | Content | Retrieval |
|------|---------|-----------|
| Instructions file | Rules and conventions | Loaded each session |
| Notes | Lessons learned, project facts | Loaded or searched by topic |
| User memory | Preferences and facts shared by the user | Retrieved when relevant |
| Episodic log | Past runs and outcomes | Searched for similar tasks |

Design rules:

- Write memory deliberately (after review or on explicit triggers), not on every turn.
- Store facts with source and date; expire or re-check stale facts.
- Keep a human-readable form; allow view, edit and delete.
- Do not store secrets or sensitive personal data without a clear need and consent; follow retention rules.
- Treat memory read from shared or external sources as untrusted.
- Test: does memory help success on the task suite, or only add noise? Remove what does not help.

## Drift control

| Symptom | Control |
|---------|---------|
| Agent forgets the goal | Goal pinned in the prefix and in state |
| Scope creep | Explicit non-goals; approval for new work |
| Repeated failing action | Repeat detection and a "do not repeat" list |
| Over-long plans | Cap plan size; re-plan at milestones |
| Self-congratulation | External verification |
| Cost creep | Spend limit and alerts on spend per step |

## Cancel, pause and handoff

- Cancel stops in-flight tools where possible, saves state and reports what is done.
- Pause saves state and releases the sandbox; resume rebuilds it from the checkpoint.
- Handoff to a human includes the goal, progress, evidence, open questions and the exact next step.

## Failure injection tests

Run the suite with injected faults and check the harness recovers or stops cleanly:

1. Tool timeout and tool error on a random step
2. Process crash between a side effect and its checkpoint
3. Model returns malformed output or a refused response
4. Context overflow mid-run
5. Hostile text in a tool result
6. Budget exhaustion at the worst moment

Record success, steps, cost and whether any side effect ran twice.
