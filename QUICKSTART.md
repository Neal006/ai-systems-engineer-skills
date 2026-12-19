# Quick Start Guide

Get the AI Systems Engineer plugin running in a few minutes.

## Install

```bash
# Add the marketplace
/plugin marketplace add Neal006/ai-systems-engineer-skills

# Install the plugin
/plugin install ai-systems-engineer@ai-systems-skills

# Restart Claude Code when prompted
```

Check that it worked: ask Claude "which skills do you have for evaluating an LLM application?" It should name `eval-engineer`.

## Use a skill

You do not call skills by name. Describe the work, and Claude loads the one that fits.

| You say | Skill that loads |
|---------|------------------|
| "Our RAG bot gives old answers. Why?" | ai-failure-debugger, then rag-systems-engineer |
| "Build an eval for our summarizer" | eval-engineer |
| "Is this +12% win rate real?" | ai-claims-auditor |
| "Review this agent for prompt injection" | ai-security-engineer |
| "Should we fine-tune or use RAG?" | model-adaptation-engineer, ai-systems-architect |

## Run the workflow

Work in a git repository that holds your AI system.

1. `/intake` once, if the system already exists. It writes `ai/system-description.md`.
2. `/scope:create "answer HR policy questions from our wiki"`. It writes a brief with a baseline and targets. Read it and approve it.
3. `/design:create C-001`. It picks the simplest pattern that can meet the brief.
4. `/eval:create C-001`. It writes the eval and measures the baseline.
5. `/build:execute C-001`. It makes the change and compares it with the baseline. It never commits.
6. `/review:run C-001`, and `/review:redteam C-001 <test-target>` for changes that touch tools or untrusted text.
7. `/ship:check C-001`. It writes the readiness review. People sign it.
8. `/operate:incident "<what went wrong>"` when something fails after release.

Commands that can run without you (`intake`, `eval:create`, `build:execute`, `review:run`, `review:redteam`, `operate:incident`) end with `DONE`, `PARTIAL:` or `BLOCKED:` when no one is there to answer.

## Use the script alone

```bash
S=plugin/runtime/aisecheck.py

# Find hard-coded secrets, unpinned models and unbounded model calls
python3 $S check --path . --fail-on error

# Did the candidate beat the baseline, or is it noise?
python3 $S compare baseline.jsonl candidate.jsonl --metric correct

# How many test cases do I need to see a 5-point gain from 80%?
python3 $S sample-size --baseline 0.80 --delta 0.05
```

For a baseline of 80% and a gain of 5 points, `sample-size` returns 906 cases per system at 5% significance and 80% power.

## Next

- [SKILLS_GUIDE.md](SKILLS_GUIDE.md) lists every skill.
- [docs/WORKFLOW_COMMANDS.md](docs/WORKFLOW_COMMANDS.md) explains each command.
- [MODELCLAUDE.md](MODELCLAUDE.md) is a template of working rules you can copy into your own project's `CLAUDE.md`.
