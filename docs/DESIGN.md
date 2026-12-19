# Design Notes

This page explains how the plugin is built, which ideas it takes from [jeffallan/claude-skills](https://github.com/jeffallan/claude-skills) (version 0.6.2, called "the source" below), and what it leaves out. Paths in the first column of the tables are files in the source repository.

---

## Words used on this page

| Term | Meaning |
|------|---------|
| Marketplace | A repository that lists plugins so Claude Code can install them. The list is `.claude-plugin/marketplace.json`. |
| Plugin | A folder of skills, commands and agents that installs as one unit. Its manifest is `plugin/.claude-plugin/plugin.json`. |
| Skill | A Markdown file (`SKILL.md`) with instructions for one kind of work. Claude loads it when your request matches. |
| Progressive disclosure | Load a short file first, and the longer reference files only when the task needs them. This saves context. |
| Eval | A repeatable test of an AI system's output quality, made of cases, graders and thresholds. |
| Eval first | Write the eval and measure a baseline before you change the system. |
| Baseline | The score to beat: the current system, or a simple non-AI method. |
| Anchored grader | A grader that scores 0, 1 or 2 by comparing with written examples of each score, so two runs give the same answer. |
| `flag-only` and `gating` | A `flag-only` item shows its score but never blocks. A `gating` item can block a release. |
| Paired bootstrap | A way to ask "is candidate better than baseline?" by resampling the same cases many times. It gives an interval, not only one number. |
| ADR | Architecture decision record: a short note of what was chosen, why, and what would change the choice. |
| Unattended run | A run where no person is there to answer questions, such as a scheduled run. |

---

## Why the source is a good model

The source solves a problem this plugin also has: a long list of expert knowledge that must fit into a model's limited context. It does this with four layers.

1. **A short skill** that says when to use it and what to do in five steps.
2. **Reference files** that hold the detail, loaded only when needed.
3. **Workflow commands** that chain the skills into a process with files as the handoff.
4. **A linter** that fails the build when a rule is broken, so quality does not depend on memory.

The plugin keeps all four layers and changes the content for AI systems engineering.

---

## What was kept, and what changed

| Source file or idea | Plugin file | What changed |
|---------------------|-------------|--------------|
| `.claude-plugin/marketplace.json` points at `./plugin`; only `plugin/` ships | `.claude-plugin/marketplace.json`, `plugin/` | Same layout. One plugin: `ai-systems-engineer`. |
| `CLAUDE.md` skill authorship standards: description format, frontmatter, section order, five-step workflow | `CLAUDE.md`, `pyproject.toml` | Same rules, enforced by the same linter. Domain list and allowed values are new. |
| 71 skills, one per language, framework or tool | 18 skills in `plugin/skills/` | One skill per engineering decision area, not per product. See below. |
| References loaded on demand (`plugin/skills/*/references/`, 395 files) | 56 files | Shorter. See "Honest limits". |
| `plugin/commands/workflow-manifest.yaml` with phases, dependencies and a YAML sidecar per command | `plugin/commands/workflow-manifest.yaml` | 8 phases from intake to operate, with `eval` before `build`. |
| `plugin/references/specs/unattended.md`: attended, unattended and wrong-session rules; `BLOCKED:` endings | `plugin/references/unattended.md` | Same three modes and same endings. Evidence commands and decision commands are named. |
| `plugin/references/review/judgment.md` and `anchors/c01.md`: 0, 1, 2 anchored items, `flag-only` until proven | `plugin/references/review/judgment.md`, `anchors/a01.md` to `a12.md`, `d01.md` to `d03.md` | New items about AI changes: eval evidence, leakage, baseline, injection controls, cost, rollback. |
| `evals/README.md`, `evals/judgment/EVAL.md`: catch rate and false-flag rate bars of 0.90 and 0.10, kappa reported | `evals/README.md` | Same two bars. Kappa is also a bar here, which is my own choice. No labeled set yet. |
| `plugin/agents/`: read-only readers, writers and a `verifier` with strict briefs | `plugin/agents/` (7 agents) | Same brief rules: never ask, never start agents, write one file, end with `Skills loaded:`. New roles: system reader, eval writer, eval runner, trace analyst, red teamer. |
| `plugin/runtime/rubric.pyz`, a zipapp run through `uv` | `plugin/runtime/aisecheck.py` | Replaced by one small standard-library script. No `uv` needed. Different checks. |
| `MODELCLAUDE.md`, a `CLAUDE.md` template for users | `MODELCLAUDE.md` | New text with AI-system rules: measure first, untrusted text, held-out data. |
| `CHANGELOG.md`, `version.json`, `skill-linter stamp` and release checks | Same files | Same process. |

---

## The 18 skills and why

The source groups skills by technology. An AI systems engineer decides things in a different shape: what pattern to use, how to measure it, what can go wrong. The skills follow those decisions.

| Question the engineer asks | Skill |
|----------------------------|-------|
| What is the simplest design that can work? | ai-systems-architect |
| What exactly are we building, and what does a simple solution score? | ai-feature-scoper |
| Is this claimed gain real? | ai-claims-auditor |
| Why did it give a wrong answer? | ai-failure-debugger |
| How should the prompt and context be built and versioned? | prompt-context-engineer |
| How do we call providers reliably and cheaply? | llm-gateway-engineer |
| How should retrieval work? | rag-systems-engineer |
| Workflow or agent, and how do we bound it? | agent-systems-architect |
| How do we design tools and MCP servers? | tool-and-mcp-engineer |
| What runtime does an agent need? | agent-harness-engineer |
| How do we measure quality? | eval-engineer |
| Where do the datasets come from? | ai-data-engineer |
| How do we serve a model? | inference-serving-engineer |
| Should we fine-tune, and how? | model-adaptation-engineer |
| How do we ship a change safely? | ai-release-engineer |
| How do we see problems in production? | ai-observability-engineer |
| What can an attacker do? | ai-security-engineer |
| What rules and records do we need? | guardrails-governance-engineer |

Three of these (`ai-feature-scoper`, `ai-claims-auditor`, `ai-failure-debugger`) are about judgment and have no direct match in the source, which is mostly about building. They exist because AI work fails most often at "what are we measuring" and "do we believe this number", not at syntax.

---

## The workflow

```
intake → scope → design → eval → build → review → ship → operate
```

The source order is intake, discovery, spec, ticket, review. The plugin keeps the idea (each phase writes files that the next one reads) and changes the middle:

- **Eval before build.** The source writes a failing test first. The AI equivalent is a baseline run on a written eval. `eval:create` must finish before `build:execute` starts.
- **Compare, do not just run.** `build:execute` ends each iteration with `aisecheck.py compare`, so a change must beat the baseline by more than noise.
- **Stop early.** Three failed iterations end in `BLOCKED:` and leave the files alone.
- **No release actions.** `ship:check` fills a readiness review. People sign it. Nothing is deployed.
- **Failures become tests.** `operate:incident` writes regression cases so the next release cannot bring the failure back silently.

---

## The script

`plugin/runtime/aisecheck.py` has four subcommands: `scan`, `check`, `compare` and `sample-size`. It uses only the Python standard library so there is nothing to install.

- `check` rules: hard-coded secrets, unpinned model ids, model calls with no timeout or token limit, missing eval files, invalid baselines, and large inline prompts. The eval check fires when the code makes model calls but the repository has no eval files or no gates file.
- `compare` runs a paired bootstrap on per-case results (10,000 resamples by default) and returns `improved`, `regressed` or `inconclusive`. It exits with 1 on `regressed`.
- `sample-size` uses the normal approximation for two proportions. For a baseline of 0.80 and a gain of 0.05, at 5% significance and 80% power, it gives 906 cases per system. The same number comes out of a hand calculation with the standard formula.
- 23 tests cover it in `tests/test_aisecheck.py`.

---

## What was not copied

- **Tracker adapters** (`plugin/references/adapters/`) for Jira, Linear, GitHub Issues and others, and the ticket commands that use them. This plugin keeps its change records as local files.
- **Goal runs** (`docs/GOAL_RUNS.md`) and the launch mechanics for long unattended runs.
- **`rubric.pyz`**, replaced by `aisecheck.py`.
- **The docs site** and its deploy workflows, the search-engine backlinks and credit lines, and the handbook sync.
- **Discovery commands** (`discovery:create`, `discovery:approve`) and the spec and ticket commands. They are on the [roadmap](../ROADMAP.md) in a different form.
- **Language, framework and cloud skills.** They are the source's job, not this plugin's.
- **Any text.** All skills, references, commands and templates are new. Only the structure and rules are borrowed.

---

## Honest limits

- **Not yet run on a real project.** The plugin passes `skill-linter check` and `release` with 0 errors and 0 warnings, and the script passes its 23 tests. The skills and commands have not been run end to end in Claude Code on a real AI system. Expect rough edges in the commands when you first use them.
- **Shorter references.** The source's reference files average about 270 lines. The 56 files here run from 83 to 137 lines, with an average of 103. They hold the decisions, tables and templates, but fewer worked examples. The linter policy here is 80 to 600 lines.
- **No labeled data for the graders.** All 15 review items are `flag-only`. They cannot gate a release until someone builds the labeled set described in `evals/README.md`.
- **Numbers in references are for orientation.** Figures such as KV cache size per token, sample sizes and cost formulas were worked by hand and checked, but they depend on your model, engine and traffic. Measure your own.
- **Author fields use `https://github.com/Neal006`.** The email in `plugin.json` is a GitHub noreply address that you should replace. The links in `plugin.json` and the install commands assume the repository is named `Neal006/ai-systems-engineer-skills`.
