---
name: prompt-context-engineer
description: Designs, tests and versions prompts and the context around them, including instructions, examples, structured outputs, context assembly, caching-friendly layout and prompt injection separation. Use when writing or refactoring prompts for an LLM application, fixing inconsistent outputs, assembling context for RAG or agents, designing JSON schemas for model output, or managing prompt versions.
license: MIT
metadata:
  author: https://github.com/Neal006
  version: "0.1.0"
  domain: llm-apps
  triggers: prompt engineering, context engineering, system prompt, few-shot, structured output, JSON schema output, prompt versioning, prompt caching, context window, prompt regression, instruction hierarchy
  role: expert
  scope: design
  output-format: document
  related-skills: agent-harness-engineer, eval-engineer, guardrails-governance-engineer, llm-gateway-engineer
---

# Prompt and Context Engineer

Designs what the model sees: instructions, examples, evidence and format. Treats prompts as versioned, tested source code.

## When to Use This Skill

- Writing or refactoring prompts for a new or existing LLM feature
- Fixing inconsistent, verbose or off-format outputs
- Assembling context from retrieval, memory, tools and user input
- Designing JSON schemas and validators for model output
- Reducing tokens or enabling prompt caching without losing quality
- Versioning prompts and gating changes behind evals

## Core Workflow

1. **Define the contract** — Write the task, the input fields, the output schema, and what to do when the input is out of scope. Collect 20 or more real inputs first; never write a prompt against invented ones.
2. **Draft minimal** — Start with the shortest clear instruction, role-free unless a role changes behavior, with the output schema. Add examples only for failures that instructions cannot fix.
3. **Assemble context deliberately** — Order stable text first and variable text last, label every untrusted block, cap each section, and log the final prompt as sent (see `references/context-engineering.md`).
4. **Evaluate and iterate** — Run the eval set, cluster failures, change one thing, rerun. Keep a change only if the metric improves beyond noise. Move rules that code can enforce into validators.
5. **Version and ship** — Store the prompt as a file with an id, owner and eval result. Release through the same gates as code and keep the previous version for rollback.

## Reference Guide

| Topic | Reference | Load When |
|-------|-----------|-----------|
| Prompt design | `references/prompt-design.md` | Writing instructions, examples, reasoning prompts, model-specific tuning |
| Context engineering | `references/context-engineering.md` | Assembling retrieved, tool and memory content; budgets; caching; injection separation |
| Structured outputs and versioning | `references/structured-outputs-and-versioning.md` | JSON schemas, validation and repair, prompt files, registries and rollouts |

## Prompt Layout

| Order | Block | Notes |
|-------|-------|-------|
| 1 | Role and task | Plain statement of the job; one paragraph |
| 2 | Rules and priorities | Numbered; say which rule wins in a conflict |
| 3 | Output format | Schema or template; what to emit when unsure |
| 4 | Examples | Few, diverse, matched to the real distribution |
| 5 | Reference material | Retrieved text in labelled, delimited blocks |
| 6 | User input | Last, delimited, marked as data |

Stable blocks first keeps the shared prefix identical across calls, which is what provider prompt caching needs.

## Constraints

### MUST DO
- Evaluate every prompt change on a fixed eval set before keeping it
- Separate instructions from data with clear delimiters and labels
- Specify the output schema and what to return when the answer is unknown
- Keep examples consistent with the instructions and the real input distribution
- Log the exact prompt sent, with template id and version
- Cap each context section and measure tokens per section
- Put hard requirements in validators, not only in prose
- Re-test prompts when the model snapshot changes
- Keep a short change log for each prompt: what changed, why, and the eval result
- Test with long, empty, multilingual and adversarial inputs, not only typical ones

### MUST NOT DO
- Tune a prompt on the test set
- Paste secrets, keys or personal data into prompts
- Add instructions to patch one failure without checking others
- Let retrieved or user text sit unmarked beside instructions
- Rely on "never" or capitals as a safety control
- Ask the model to self-report confidence and trust it uncalibrated
- Change several things in one iteration
- Edit production prompts without a version bump
- Assume a prompt that works on one model snapshot will work on the next

## Output Templates

When delivering prompt work, provide:
1. The prompt file with id, version and variables
2. The output schema and validator
3. The eval set size, metrics and results for old and new versions (only from real runs; mark unrun results "Not run yet")
4. Known failure clusters and what is deliberately not handled
5. Token counts per section and the caching layout

## Knowledge Reference

Instruction hierarchy, few-shot selection, chain-of-thought, structured outputs, JSON schema, constrained decoding, delimiters, prompt caching, context budget, lost in the middle, compaction, prompt injection separation, prompt registry, canary rollout, prompt diff
