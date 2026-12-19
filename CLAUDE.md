# AI Systems Engineer Skills Project Configuration

> This file governs Claude's behavior when working on this repository.

---

## Skill Authorship Standards

Skills follow the [Agent Skills specification](https://agentskills.io/specification). This section covers project conventions that go beyond the base spec. `skill-linter` enforces most of them; run `make validate` before every commit.

### The Description Trap

Never put process steps in a description. When a description lists steps, an agent follows the short version and skips the skill body.

**Format:** `[Brief capability statement]. Use when [triggering conditions].` At most 1024 characters, on one line.

**Bad:** `Use for evals. First write cases, then run them, then compare.`

**Good:** `Builds evaluation systems for LLM applications, covering test set design and judge calibration. Use when measuring quality, adding regression tests or gating releases on evals.`

### Frontmatter

```yaml
---
name: skill-name-with-hyphens
description: [Capability]. Use when [triggers].
license: MIT
allowed-tools: Read Grep Glob        # optional; space-separated; no bare Bash
metadata:
  author: https://github.com/Neal006
  version: "0.1.0"
  domain: evaluation
  triggers: eval, judge, regression
  role: engineer
  scope: implementation
  output-format: code
  related-skills: ai-data-engineer, ai-release-engineer
---
```

- `domain`, `role`, `scope` and `output-format` come from the lists in `pyproject.toml`.
- `related-skills` must be reciprocal: if A names B, B names A.
- Any skill named inside a SKILL.md body must also be in `related-skills`.
- Use `allowed-tools` only for skills that must stay read-only, such as `ai-security-engineer`.

### Body structure

Sections appear in this order, with 60 to 100 non-blank lines:

1. Role Definition
2. When to Use This Skill
3. Core Workflow (exactly five numbered steps)
4. Reference Guide (a table: topic, reference path, load when)
5. Constraints (MUST DO and MUST NOT DO)
6. Output Templates
7. Knowledge Reference

### Reference files

- Live in `references/` inside the skill, 80 to 600 lines each, one topic per file.
- A SKILL.md cites them as backticked paths, never Markdown links.
- Every reference is listed in the skill's Reference Guide table, and every table row points to a file that exists.
- Put numbers in a reference only if you can show where they come from. Work the arithmetic and check it by running it.

### What a good skill does

- States a decision, then the evidence that would change it.
- Names the failure mode it guards against.
- Gives templates the user can copy, with placeholders marked.
- Says what to leave out, since every extra line costs context.

---

## Workflow Command Standards

- A command lives in `plugin/commands/` with a Markdown file, a YAML sidecar, a page in `docs/workflow/` and an entry in `plugin/commands/workflow-manifest.yaml` and in `plugin/.claude-plugin/plugin.json`.
- Frontmatter holds `name`, `description` and `argument-hint`. The hint matches the YAML.
- Every command opens its Mode section by reading `${CLAUDE_PLUGIN_ROOT}/references/unattended.md`.
- A command never commits, deploys, merges or messages anyone. `build:execute` may only propose a commit message, and that message has one trailer: `Change: <id>`.
- A stuck command ends with `BLOCKED: <reason>`, not a question nobody can answer.
- Agents never ask the owner, never start other agents, write only the file named in their brief, and end with `Skills loaded: ...`.

## Review graders

Each review item lives in `plugin/references/review/anchors/` with a 0, 1 and 2 example. An item starts `flag-only`. It becomes `gating` only after the bars in `evals/README.md` pass on a labeled set.

## The script

`plugin/runtime/aisecheck.py` uses only the Python standard library. Keep it that way. Every rule has a test in `tests/test_aisecheck.py`; build fake secrets in tests by joining strings at runtime so the repository holds no credential-like text.

## Commit rules

- Never add `Co-Authored-By` trailers for Claude or any other assistant.
- Keep a change to one topic. Update `CHANGELOG.md` under `[Unreleased]`.
- Run `skill-linter stamp` after adding skills, commands or reference files so `version.json` stays current.
