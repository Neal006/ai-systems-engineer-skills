# ship:check

Gather the evidence for a release, fill the readiness review and recommend ready or not ready. It never deploys.

---

## Inputs

| Name | Type | Required | Description |
|------|------|----------|-------------|
| `change-id` | string | yes | A change with review results |

## Outputs

- `ai/changes/<id>/ship/readiness.md`, one row per question with its evidence, open findings and a recommendation
- `ai/changes/<id>/ship/verification.md`, the rerun of the release eval and the version check
- `ai/system-card.md`, updated when users can see the behavior change

## How it runs

1. **Collects the evidence.** For a change of class C2 or higher it needs the review and red-team reports.
2. **Rechecks the numbers.** A `verifier` agent reruns the gate comparison and confirms the versions in the release note match the code.
3. **Fills the review.** A row without evidence is `no`. Critical findings cannot be accepted.
4. **Recommends.** The result is `ready`, `ready with accepted risks` or `not ready`.
5. **Leaves the sign-off to people.** The owner signs, and an independent reviewer signs separately.

## Next Steps

The release owner runs the staged rollout from the design. After release, use `operate:incident` when something fails.
