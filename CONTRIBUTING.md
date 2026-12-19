# Contributing

Thank you for helping. This guide covers how to propose a change and what to run before you open a pull request.

## Before you start

- Open an issue first for a new skill, a new command or a change to a review item. A short description of the problem is enough.
- Read [CLAUDE.md](CLAUDE.md). It lists the rules that `skill-linter` enforces.

## Set up

```bash
pip install skill-linter==0.5.1 pytest
make validate
make test
```

To try your working copy inside Claude Code, see [docs/local_skill_development.md](docs/local_skill_development.md) (`make dev-link`). To build the docs site, run `make site`. The site is built from the Markdown in this repository, so edit the Markdown, not `site/src/content/docs/`.

## Add or change a skill

1. Create `plugin/skills/<name>/SKILL.md` and `references/` files that follow [CLAUDE.md](CLAUDE.md).
2. Add the skill to `SKILLS_GUIDE.md` and to `related-skills` of each skill it names (the link must go both ways).
3. Run `skill-linter stamp` so `version.json` shows the new counts.
4. Run `make validate`. It must finish with 0 errors.
5. Add a line under `[Unreleased]` in `CHANGELOG.md`.

## Add or change a command

1. Write `plugin/commands/<phase>/<name>.md` and its `.yaml` sidecar.
2. Add the command to `plugin/commands/workflow-manifest.yaml` and to the `commands` map in `plugin/.claude-plugin/plugin.json`.
3. Write `docs/workflow/<phase>-<name>.md`. Its name matches the `description` field in the YAML.
4. Check that the command does not commit, deploy or message anyone.

## Change a review item

A review item stays `flag-only` until it meets the bars in [evals/README.md](evals/README.md) on a labeled set. Include the labeled cases in the pull request. Do not promote an item to `gating` in the same change that rewrites its anchors.

## Change the script

Keep `aisecheck.py` standard-library only. Add a test for each new rule or option. Build fake secrets in tests by joining strings at runtime.

## Pull requests

- One topic for each pull request.
- Describe what changed and how you checked it.
- Do not add co-author trailers for assistants to commit messages.

## License

By contributing you agree that your work is released under the MIT license.
