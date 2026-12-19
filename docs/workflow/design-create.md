# design:create

Choose the simplest pattern that can meet the brief, and write the design with its failure modes, budgets, security notes and rollout class.

---

## Inputs

| Name | Type | Required | Description |
|------|------|----------|-------------|
| `change-id` | string | yes | The change id from `scope:create`, for example `C-001` |

## Outputs

- `ai/changes/<id>/design.md`, with the pattern rung and the reason, the architecture, trust boundaries, failure modes with tests, budgets, decision records, the change class and the rollout and rollback outline

## How it runs

1. **Checks the brief.** It stops when the brief is missing or not approved.
2. **Climbs the ladder from the bottom.** It starts at a single prompt and moves up (retrieval, tools, a workflow, an agent, adaptation) only when a measured result or a stated limit says the rung below cannot do the job.
3. **Loads matching skills.** Retrieval, agents, prompts, gateway, serving and data skills are loaded only when the chosen pattern needs them.
4. **Writes the design.** Budgets show where each number came from. Decisions are recorded with the assumption ids they rest on.
5. **Adds the threat and governance pass.** Threats name the component they touch.
6. **Waits for approval.** Unattended runs end with `BLOCKED:` and a draft.

## Next Steps

Run `eval:create <change-id>`.
