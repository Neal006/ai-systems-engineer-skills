# Skills Quick Reference Guide

A guide for choosing the right skill for your task. For installation, see [Quick Start](QUICKSTART.md). For the full project, see [README](README.md).

---

## When to Use Each Skill

### Architecture
- **[ai-systems-architect](plugin/skills/ai-systems-architect/SKILL.md)**: Designs end-to-end AI system architectures by picking the simplest pattern that meets the requirement (prompt, structured output, workflow, RAG, tool use, agent, adapted model), mapping failure modes and recording decisions as ADRs

### Workflow and Judgment
- **[ai-claims-auditor](plugin/skills/ai-claims-auditor/SKILL.md)**: Audits claims about AI system quality, such as accuracy gains, win rates, cost savings and safety, for leakage, weak baselines, small samples, judge bias and demo-to-production gaps
- **[ai-failure-debugger](plugin/skills/ai-failure-debugger/SKILL.md)**: Diagnoses wrong, flaky or regressed behavior in LLM, RAG and agent systems by replaying traces, classifying the failure and bisecting model, prompt, data, index and tool changes
- **[ai-feature-scoper](plugin/skills/ai-feature-scoper/SKILL.md)**: Turns a vague AI feature idea into a testable system brief with a task definition, non-AI baseline, success metrics and thresholds, risk tier, data availability, budgets and a go or no-go spike plan

### LLM Apps
- **[llm-gateway-engineer](plugin/skills/llm-gateway-engineer/SKILL.md)**: Builds the reliability, routing, caching and cost-control layer between applications and LLM providers, including timeouts, retries, fallbacks, rate limits, budgets, streaming and batch use
- **[prompt-context-engineer](plugin/skills/prompt-context-engineer/SKILL.md)**: Designs, tests and versions prompts and the context around them, including instructions, examples, structured outputs, context assembly, caching-friendly layout and prompt injection separation

### Retrieval
- **[rag-systems-engineer](plugin/skills/rag-systems-engineer/SKILL.md)**: Designs, builds and operates retrieval-augmented generation systems across ingestion, chunking, embeddings, hybrid search, reranking, access control, index freshness and retrieval evaluation

### Agents and Tools
- **[agent-harness-engineer](plugin/skills/agent-harness-engineer/SKILL.md)**: Builds the runtime around an LLM agent, covering the loop controller, context assembly and compaction, sandboxed execution, permissions, memory, long-running and resumable tasks, and run observability
- **[agent-systems-architect](plugin/skills/agent-systems-architect/SKILL.md)**: Designs agentic systems, choosing between fixed workflows and model-directed loops, and specifying state, planning, multi-agent handoffs, termination, budgets and human approval points
- **[tool-and-mcp-engineer](plugin/skills/tool-and-mcp-engineer/SKILL.md)**: Designs and builds tools for LLM agents and Model Context Protocol (MCP) servers, covering tool naming, schemas, descriptions, error messages, result shaping, authentication, permissions and tool tests

### Evaluation and Data
- **[ai-data-engineer](plugin/skills/ai-data-engineer/SKILL.md)**: Builds datasets for AI systems, covering data collection, labeling guidelines, annotation quality, synthetic data, deduplication, splits, contamination checks, privacy and dataset versioning
- **[eval-engineer](plugin/skills/eval-engineer/SKILL.md)**: Builds evaluation systems for LLM applications, covering test set design, metrics, LLM-as-judge calibration, agent and trajectory evals, regression suites, CI gates and statistical comparison

### Models and Serving
- **[inference-serving-engineer](plugin/skills/inference-serving-engineer/SKILL.md)**: Designs and tunes model inference serving, covering serving engines, GPU memory and KV cache, batching, quantized serving, streaming, autoscaling, capacity planning and edge deployment
- **[model-adaptation-engineer](plugin/skills/model-adaptation-engineer/SKILL.md)**: Decides whether and how to adapt a model, covering prompting versus retrieval versus fine-tuning, supervised fine-tuning, LoRA and QLoRA, preference tuning, distillation and quantization, with evals before and after

### Release and Platform
- **[ai-release-engineer](plugin/skills/ai-release-engineer/SKILL.md)**: Ships AI systems safely, covering versioning of prompts, models, indexes and datasets, CI gates with evals, shadow and canary rollouts, feature flags, A/B tests, rollback and release readiness reviews

### Observability
- **[ai-observability-engineer](plugin/skills/ai-observability-engineer/SKILL.md)**: Instruments AI systems in production, covering tracing of model, retrieval and tool calls, quality monitoring, cost and latency metrics, drift detection, user feedback loops, sampling for review and alerting

### Safety and Governance
- **[ai-security-engineer](plugin/skills/ai-security-engineer/SKILL.md)**: Reviews and threat-models AI systems for prompt injection, data leakage, excessive agency, insecure tool and plugin use, supply chain risk and model abuse, and returns a severity-ranked report with fixes
- **[guardrails-governance-engineer](plugin/skills/guardrails-governance-engineer/SKILL.md)**: Designs guardrails and governance for AI systems, covering input and output filters, PII and privacy controls, refusal and escalation policy, risk tiering, human oversight, audit logs, system cards and regulatory mapping

---

## Common Workflows

### Start a new AI feature
1. `scope:create` with the idea. `ai-feature-scoper` and `ai-claims-auditor` shape the brief.
2. `design:create`. `ai-systems-architect` picks the pattern; domain skills fill in the parts.
3. `eval:create`. `eval-engineer` and `ai-data-engineer` write the measurement and the baseline.
4. `build:execute`, `review:run`, `review:redteam`, `ship:check`.

### Fix a bad answer in production
1. `operate:incident` with the description or a trace id. `ai-failure-debugger` finds the first wrong step.
2. `eval:create` for the fix, so the failure becomes a test case.

### Check a claim before you trust it
1. Ask `ai-claims-auditor` about the number, for example a win rate from a demo.
2. Use `aisecheck.py compare` on two runs to see if the gain is larger than noise.

### Adopt a system you did not build
1. `intake`. Then read `ai/system-description.md` before you plan anything.
