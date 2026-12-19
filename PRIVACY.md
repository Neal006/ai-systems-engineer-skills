# Privacy

This plugin collects no data. It has no servers, no telemetry and no network code.

- Skills and agents are Markdown instructions that Claude Code reads. They read and write only the files you ask Claude to work on.
- The workflow commands write Markdown, JSON and JSONL files to `ai/` and `evals/` in your repository. They never commit, deploy or send messages.
- `plugin/runtime/aisecheck.py` uses only the Python standard library, reads the paths you give it and prints to your terminal.
- Eval runs call the model provider that your own project already uses, under your own account and your own spend cap. This plugin does not add a provider and does not see your keys.

What your model provider does with the text you send is set by that provider's own terms. Check them before you put customer data into an eval set.

Questions about this project go to the issue tracker at https://github.com/Neal006/ai-systems-engineer-skills/issues.
