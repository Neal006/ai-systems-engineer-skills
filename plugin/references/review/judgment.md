# Judgment Grading

How a grader agent scores a change against the review items. `review:run` starts the grader and names the item set: change items A01 to A12 (`anchors/a01.md` to `anchors/a12.md`) or documentation items D01 to D03 (`anchors/d01.md` to `anchors/d03.md`). The grader scores; the command decides what a score means.

## What the grader reads

- The anchor file of every item in its set, in full
- The change brief (`ai/changes/<id>/brief.md`) and its design record, when they exist
- The diff against the merge base, without commit messages (`git diff <merge-base>...HEAD`)
- The eval reports the change names (baseline and candidate result files)
- `review/check.json`, the deterministic results from `aisecheck.py check`, so it never re-judges what a check already decided

A grader never reads old judgment files, decision logs or commit messages. Earlier rulings and the author's own account of the work would steer the score.

## Scoring

Score each item 0, 1 or 2:

1. Read the item's three anchors, `## 0`, `## 1` and `## 2`, and their examples.
2. Collect the evidence for the item from the diff and the eval reports, each piece as `path::symbol` (a file path alone when no symbol fits), or `run:<eval run id>` for a result.
3. Give the **lowest** score whose anchor the evidence matches. One instance that matches `## 0` makes the score 0, however much else matches `## 2`.
4. With no evidence either way (the item has nothing to judge in this change), score 2 and write `nothing to judge` as the evidence.

A score of 0 is a flag. The grader never decides whether an item blocks a release.

## Output

Write one file, `review/judgment-change.md` or `review/judgment-docs.md`, and nothing else:

```markdown
# Judgment: <change|docs>

| Item | Score | Anchor | Evidence | Status |
|------|-------|--------|----------|--------|
| A01 | 2 | 2 | `evals/support/test_refusals.py::test_refuse_dosing`, `run:2026-12-18T09-12` | flag-only |
```

- **Item:** the item id from the anchor file's heading
- **Score:** 0, 1 or 2
- **Anchor:** the anchor the evidence matched
- **Evidence:** the references, separated by commas
- **Status:** copied from the anchor file (`flag-only` or `gating`)

## Flag-only and gating

Every anchor starts as `flag-only`: a score of 0 is reported but does not block. An item becomes `gating` only after an eval shows the grader meets all three bars on labeled cases: it catches at least the target share of known bad changes, it falsely flags no more than the target share of good changes, and it agrees with human scores at the target Cohen's kappa (the bars live in `evals/README.md`). Until then, the command lists flags and the human decides.

## After grading

The command turns each 0 into a finding using `references/severity.md`, shows the table, and proposes the smallest fix for each. Repeated 0 scores on one item across changes are a signal to improve the system, the guide or the anchor itself, so the review agent records them for the weekly review.
