# Changelog

All notable changes to this project are recorded here. The format follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/) and the project uses [semantic versioning](https://semver.org/).

## [Unreleased]

### Added

- Repository front page in the style of the reference skills repository: banner, badges, quick start, usage patterns and a workflow diagram
- `examples/` with three walkthroughs and a social preview image in `assets/`
- `site/`, an Astro Starlight docs site built from the repository Markdown, with a deploy workflow for GitHub Pages
- `docs/INTAKE.md` and `docs/local_skill_development.md`, plus `make dev-link` and `make dev-unlink`
- GitHub issue and pull request templates, CI, release and docs workflows, and Dependabot for Actions
- Repository checks in `scripts/` and editor, lint and pre-commit settings

## [0.1.0] - 2026-12-19

### Added

- 18 skills in 10 domains for AI systems engineering, each with a routing table and reference files
- 9 workflow commands in 8 phases, from `intake` to `operate:incident`
- 7 agents for reading a system, writing and running evals, analyzing traces, red teaming, grading and verifying
- Anchored review graders A01 to A12 and D01 to D03, starting as flag-only
- `plugin/runtime/aisecheck.py`, a stdlib-only script with `scan`, `check`, `compare` and `sample-size`
- Templates for the system description, brief, design, eval plan, system card, readiness review and postmortem

[Unreleased]: https://github.com/Neal006/ai-systems-engineer-skills/compare/v0.1.0...HEAD
[0.1.0]: https://github.com/Neal006/ai-systems-engineer-skills/releases/tag/v0.1.0
