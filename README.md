<p align="center">
  <img alt="AI Systems Engineer Skills" src="https://capsule-render.vercel.app/api?type=waving&color=gradient&customColorList=12,14,25,27&height=200&section=header&text=AI%20Systems%20Engineer&fontSize=70&fontColor=ffffff&animation=fadeIn&fontAlignY=35&desc=18%20Skills%20%E2%80%A2%209%20Workflows%20%E2%80%A2%20Built%20for%20AI%20Systems%20Engineers&descSize=20&descAlignY=55" width="100%"/>
</p>

<p align="center">
  <a href="https://github.com/Neal006/ai-systems-engineer-skills"><img src="https://img.shields.io/badge/version-0.1.0-blue.svg?style=for-the-badge" alt="Version"/></a>
  <a href="LICENSE"><img src="https://img.shields.io/badge/license-MIT-green.svg?style=for-the-badge" alt="License"/></a>
  <a href="https://github.com/Neal006/ai-systems-engineer-skills"><img src="https://img.shields.io/badge/Claude_Code-Plugin-purple.svg?style=for-the-badge" alt="Claude Code"/></a>
  <a href="https://github.com/Neal006/ai-systems-engineer-skills/stargazers"><img src="https://img.shields.io/github/stars/Neal006/ai-systems-engineer-skills?style=for-the-badge&color=yellow" alt="Stars"/></a>
  <a href="https://github.com/Neal006/ai-systems-engineer-skills/actions/workflows/ci.yml"><img src="https://img.shields.io/github/actions/workflow/status/Neal006/ai-systems-engineer-skills/ci.yml?branch=main&style=for-the-badge&label=CI" alt="CI"/></a>
</p>

---

## Quick Start

```bash
/plugin marketplace add Neal006/ai-systems-engineer-skills
```
**Then, install the skills:**
```bash
/plugin install ai-systems-engineer@ai-systems-skills
```

For all installation methods and first steps, see the [**Quick Start Guide**](QUICKSTART.md).

**Full documentation:** [neal006.github.io/ai-systems-engineer-skills](https://neal006.github.io/ai-systems-engineer-skills)

## What's New in v0.1.0

v0.1.0 is the first release. It applies the structure of [jeffallan/claude-skills](https://github.com/jeffallan/claude-skills) (skills, on-demand references, workflow commands and a linter) to AI systems engineering. See [Design Notes](docs/DESIGN.md) for what was kept and what was left out.

**Skills**
- 18 skills in 10 domains, from `ai-systems-architect` and `eval-engineer` to `ai-security-engineer` and `inference-serving-engineer`. Each skill has a five-step workflow and a routing table to its reference files.
- Three judgment skills, `ai-feature-scoper`, `ai-claims-auditor` and `ai-failure-debugger`, cover the questions that sink AI projects before any code: what are we measuring, do we believe this number, and where did the answer first go wrong.

**Eval-first workflow**
- 9 workflow commands in 8 phases take one change from idea to incident response. `eval:create` runs before `build:execute`, so the baseline exists before the change does. See [Workflow Commands](docs/WORKFLOW_COMMANDS.md).
- `build:execute` compares each iteration with the baseline and stops with `BLOCKED:` after three failed rounds. `ship:check` writes a readiness review and never deploys. `operate:incident` turns a failure into regression cases.

**Review**
- `review:run` runs deterministic checks first, then graders that score a change on 15 review items, 0, 1 or 2 each, against written anchors. All start as `flag-only`. `review:redteam` attacks a test target you name and nothing else.

**Tooling**
- `aisecheck.py` is one Python file with no dependencies. It finds secrets, unpinned models and unbounded model calls, compares two eval runs with a paired bootstrap and sizes a test set.
- The plugin passes `skill-linter` with 0 errors and 0 warnings and `claude plugin validate`.

## Skills

<!-- SKILL_COUNT -->18<!-- /SKILL_COUNT --> specialized skills across 10 categories covering architecture, LLM apps, retrieval, agents and tools, evaluation and data, models and serving, release, observability, safety and governance, and judgment skills for scoping, auditing and debugging.

See [**Skills Guide**](SKILLS_GUIDE.md) for the full list, decision trees, and workflow combinations.

## Usage Patterns

### Context-Aware Activation

Skills activate automatically based on your request:

```bash
# Retrieval
"Our RAG bot answers from an old policy page"
→ Activates: AI Failure Debugger, RAG Systems Engineer → Loads: references/failure-taxonomy.md

# Evaluation
"Build an eval for our summarizer and gate releases on it"
→ Activates: Eval Engineer → Loads: references/eval-design.md, references/regression-and-ci.md

# Security
"Review this agent for prompt injection"
→ Activates: AI Security Engineer → Loads: references/threat-model.md, references/prompt-injection.md
```

### Multi-Skill Workflows

Complex tasks combine multiple skills:

```
New AI Feature:      AI Feature Scoper → AI Systems Architect → Eval Engineer → Prompt Context Engineer → AI Release Engineer
Production Failure:  AI Failure Debugger → AI Observability Engineer → Eval Engineer → AI Release Engineer
Agent Hardening:     Agent Systems Architect → Tool and MCP Engineer → AI Security Engineer → Guardrails Governance Engineer
```

## Eval-First Engineering

Measure before you change. `eval:create` writes the cases, graders and gates and records a baseline, and `build:execute` must beat it by more than run-to-run noise. See the [**Design Notes**](docs/DESIGN.md) for the reasoning, and [`MODELCLAUDE.md`](MODELCLAUDE.md) for a `CLAUDE.md` template that carries the same rules into your own project.

## Project Workflow

The <!-- WORKFLOW_COUNT -->9<!-- /WORKFLOW_COUNT --> workflow commands take one change to an AI system from idea to release: `scope:create` writes the brief, `design:create` picks the simplest pattern, `eval:create` writes the measurement, `build:execute` makes the change, `review:run` and `review:redteam` check it, and `ship:check` prepares the sign-off. `operate:incident` handles failures after release.

```mermaid
flowchart LR
  intake["intake<br>(once)"] -.-> scope["scope:create"]
  scope --> design["design:create"] --> evalc["eval:create"] --> build["build:execute"]
  build --> review["review:run<br>review:redteam"] --> ship["ship:check"]
  ship -->|released| operate["operate:incident"]
  operate -.->|failure becomes a test| evalc
  review -.->|findings| build
```

> [!TIP]
> **Setup:** the commands work inside a git repository that holds your AI system. They write Markdown, JSON and JSONL files to `ai/` and `evals/`, and never commit, deploy or message anyone. See [**Workflow Commands**](docs/WORKFLOW_COMMANDS.md).

## Documentation

- [**Quick Start Guide**](QUICKSTART.md) - Installation and first steps
- [**Skills Guide**](SKILLS_GUIDE.md) - Skill reference and decision trees
- [**Workflow Examples**](examples/README.md) - Step-by-step multi-skill walkthroughs
- [**Workflow Commands**](docs/WORKFLOW_COMMANDS.md) - Project workflow commands guide
- [**Intake**](docs/INTAKE.md) - Adopt an existing AI system
- [**Design Notes**](docs/DESIGN.md) - How the plugin is built and what it borrows
- [**Local Development**](docs/local_skill_development.md) - Local skill development
- [**Contributing**](CONTRIBUTING.md) - Contribution guidelines
- **plugin/skills/\*/SKILL.md** - Individual skill documentation
- **plugin/skills/\*/references/** - Deep-dive reference materials

## Contributing

See [**Contributing**](CONTRIBUTING.md) for guidelines on adding skills, writing references, and submitting pull requests.

## Changelog

See [Changelog](CHANGELOG.md) for full version history and release notes.

## License

MIT License. See the [LICENSE](LICENSE) file for details.

## Support

- **Issues:** [GitHub Issues](https://github.com/Neal006/ai-systems-engineer-skills/issues)
- **Discussions:** [GitHub Discussions](https://github.com/Neal006/ai-systems-engineer-skills/discussions)
- **Repository:** [github.com/Neal006/ai-systems-engineer-skills](https://github.com/Neal006/ai-systems-engineer-skills)

## Author

Built by [**Neal006**](https://github.com/Neal006).

## Star History

[![Star History Chart](https://api.star-history.com/svg?repos=Neal006/ai-systems-engineer-skills&type=date&legend=top-left)](https://www.star-history.com/#Neal006/ai-systems-engineer-skills&type=date&legend=top-left)

---

**Built for Claude Code** | **<!-- WORKFLOW_COUNT -->9<!-- /WORKFLOW_COUNT --> Workflows** | **<!-- REFERENCE_COUNT -->56<!-- /REFERENCE_COUNT --> Reference Files** | **<!-- SKILL_COUNT -->18<!-- /SKILL_COUNT --> Skills**
