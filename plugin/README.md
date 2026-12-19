# AI Systems Engineer Skills

Specialized skills for Claude Code that cover the work of an AI Systems Engineer: choosing an architecture, building LLM apps, retrieval and agents, writing evals, serving models, releasing safely, watching quality in production and keeping the system secure. A small workflow takes one change from idea to incident response, eval first.

## What's included

Each skill covers one discipline. Claude loads a skill when your request matches it and reads the deeper reference files only when the task needs them.

- 18 skills in 10 domains: architecture, workflow, LLM apps, retrieval, agents, evaluation, models, platform, observability and safety
- 9 workflow commands in 8 phases: `intake`, `scope:create`, `design:create`, `eval:create`, `build:execute`, `review:run`, `review:redteam`, `ship:check` and `operate:incident`
- 7 agents that do the narrow jobs inside those commands: reading a system, writing evals, running evals, analyzing traces, red teaming, grading and verifying
- One small script, `runtime/aisecheck.py`, that checks code and eval files, compares two eval runs with a paired bootstrap and sizes a test set

## Install

```bash
/plugin marketplace add Neal006/ai-systems-engineer-skills
/plugin install ai-systems-engineer@ai-systems-skills
```

The script needs Python 3.10 or newer and nothing else. The commands need a git repository to work in.

## What the plugin reads, writes and fetches

Skills are Markdown instructions, so they read and write only what you ask Claude to work on.

Workflow commands read your code, prompts, configs, eval files and traces you point them at. They write plain Markdown, JSON and JSONL files into `ai/` and `evals/` in your repository and never commit, deploy, merge or send messages. The agents (`agents/`) read your repository and write only the one file named in their brief. `build:execute` edits application code in your working tree, and only after you approve its plan when you run it attended.

The plugin fetches nothing and has no network code. Eval runs call whichever model provider your own project is already set up to call, under the spend cap you give. `review:redteam` attacks only a local, test or sandbox target that you name.

## Learn more

See `docs/DESIGN.md` in the repository for how the plugin is organized and which ideas it takes from `jeffallan/claude-skills`.

## License

MIT
