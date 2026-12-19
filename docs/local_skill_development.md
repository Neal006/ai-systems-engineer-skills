# Local Skill Development Workflow

How to develop and test this plugin without releasing a new version.

## Quick Start

The Makefile has targets that link your working copy into the plugin cache:

```bash
make dev-link    # Link your working copy to the plugin cache
make dev-unlink  # Restore the released version
```

Restart Claude Code after running either command.

### One session only: `--plugin-dir`

To try the working copy in a single session without touching the plugin cache, start Claude Code with the repository's `plugin/` folder as a plugin directory:

```bash
claude --plugin-dir ~/path/to/ai-systems-engineer-skills/plugin
```

That session loads the skills, commands and agents from your working copy. Every other session keeps the installed version.

### Try the whole install path

To test the marketplace file and the install together, add your working copy as a local marketplace:

```bash
claude plugin marketplace add ./ai-systems-engineer-skills
claude plugin install ai-systems-engineer@ai-systems-skills
```

---

## How Plugin Loading Works

Claude Code loads plugins from a cache folder, not from your source:

```text
~/.claude/plugins/cache/ai-systems-skills/ai-systems-engineer/0.1.0/
```

The path is `<marketplace>/<plugin>/<version>`. `make dev-link` moves the cached copy aside and puts a symlink to `plugin/` in its place. `make dev-unlink` removes the symlink and restores the copy.

## Check your changes

```bash
make validate    # skill-linter check and release, and the stamp check
make test        # unit tests for aisecheck.py
claude plugin validate .        # the marketplace file
claude plugin validate plugin   # the plugin, with its skills, agents and commands
```

`claude plugin details ai-systems-engineer@ai-systems-skills` shows the component inventory and the projected token cost. The always-on cost is the text of each skill's name and description, loaded into every session. Keep descriptions short.

## Common problems

| Problem | Cause | Fix |
|---------|-------|-----|
| A new skill does not load | Claude Code was not restarted | Restart after `dev-link` |
| `H16 stamps-current` fails | You added a skill, command or reference file | Run `skill-linter stamp` |
| `LINK-02` fails | A relative `.md` path in a reference does not resolve | Name the template in words, or fix the path |
| `dev-link` says the cache folder is missing | The plugin is not installed yet | Install it once, then link |
