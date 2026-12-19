# Evals

This folder holds the tests for the plugin's own judgment: the review graders and the intake readers. They answer one question: can we trust this grader to flag real problems without crying wolf?

## Why graders start as `flag-only`

A grader that scores 0, 1 or 2 against written examples is a classifier. Until we know its catch rate and false-flag rate on labeled cases, its output is advice. A `flag-only` item shows its score in the report and never blocks a release. A `gating` item can block.

## Bars for promotion to `gating`

An item moves from `flag-only` to `gating` when all of these hold on a labeled set that was not used to write its anchors. The catch and false-flag bars are the ones in the source project's `evals/judgment/EVAL.md`. The kappa bar and the case counts are this project's own starting values and may change once real data exists.

| Measure | Bar |
|---------|-----|
| Cases | At least 30 labeled changes, with at least 10 that have the problem |
| Catch rate | At least 90% of the changes with the problem get a 0 |
| False-flag rate | At most 10% of clean changes get a 0 |
| Agreement | Cohen's kappa of at least 0.7 between two grader runs on the same cases |

Cohen's kappa measures how often two raters agree beyond what chance would give. The source project reports it for each item; this project also uses it as a bar.

## Planned layout

```
evals/
  README.md          this file
  judgment/          labeled cases for items A01 to A12 and D01 to D03
  intake/            a small system with known facts, to test the readers
```

Each case folder holds the diff or files, the expected score and a one-line reason. The cases for an item are written by someone who did not write its anchors.

## Running

Run the grader on every case, read the scores against the expected ones and compute the three measures. Save the table in the item's folder with the grader version and the date. When you change an anchor, run the whole set again. A promoted item that falls below a bar goes back to `flag-only`.

## Status

All 15 items are `flag-only`. No labeled set exists yet; building it is the first item on [ROADMAP.md](../ROADMAP.md).
