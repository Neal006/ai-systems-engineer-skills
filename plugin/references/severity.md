# Severity

One scale for findings in reviews, red-team reports, audits and incident triage. Use the lowest level whose description fits all the evidence, then raise it if impact is higher than the description assumes.

| Level | Meaning | Examples | Expected response |
|-------|---------|----------|-------------------|
| Critical | Real harm is likely or already happening: data of other users exposed, unapproved irreversible action, unsafe output to users, large uncontrolled spend | Cross-tenant retrieval; a write tool reachable from untrusted content; a runaway loop with no spend limit | Stop the release or disable the feature; fix before any further rollout |
| High | Serious failure under plausible conditions | Missing eval for a changed behavior in a risk tier T2 or higher feature; no rollback path; unpinned model alias in production | Fix before release; a named owner and date |
| Medium | Failure under unusual conditions, or a weak control | Slice with too few cases to judge; judge not calibrated; no alert on cost spike | Fix soon; may ship with an accepted risk note |
| Low | Hardening or hygiene gap | Missing request id in logs; prompt not in a file | Backlog |
| Info | Observation with no required action | Context size is near, but under, the budget | None |

## Rules

1. Every finding names its evidence: `path::symbol`, `path:line`, an eval run id or a trace id.
2. A finding without evidence is an open question, not a finding.
3. State impact in plain words: who is harmed or what is lost, and how.
4. Do not average severities. One Critical item makes the overall result Critical.
5. A fix is not complete until a test, eval case or monitor would catch the problem if it returned.
6. When two reviewers disagree by more than one level, record both and ask the owner.

## Severity versus risk tier

The feature's risk tier (see `references/templates/system-description.md` for where it is recorded) raises the stakes. The same gap is one level higher in a high-risk tier than in a minimal tier. State the tier next to the result.

## Report table

```markdown
| Id | Severity | Title | Evidence | Fix | Verify |
|----|----------|-------|----------|-----|--------|
| F-01 | High | Candidate prompt untested on refusal cases | evals/gates.yaml::standard | Add refusal slice, rerun | eval run shows slice n >= 30 |
```
