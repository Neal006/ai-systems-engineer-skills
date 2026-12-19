# Intake Checklist

Use this list when documenting an existing AI system with `intake`. The goal is a system description that a new engineer can trust. Every statement cites code, config, a trace or an eval run. Mark anything you could not verify as `unverified`.

## 1. Purpose and users

- [ ] What job does the system do, and for whom?
- [ ] What is explicitly out of scope?
- [ ] Who owns it? Who is on call?
- [ ] Risk tier, if one is recorded (see `references/templates/system-description.md`)

## 2. Entry points and flow

- [ ] Every entry point (API route, UI, queue, schedule), as `path::symbol`
- [ ] The path a request takes, from input to output, as a numbered list
- [ ] Where untrusted text enters a prompt (user input, files, web, tool results, retrieval)

## 3. Models and prompts

- [ ] Each model call: provider, model id (dated or alias), settings, timeout, token limit
- [ ] Where prompts live; whether they are versioned files or inline strings
- [ ] Structured output or tool schemas in use
- [ ] Fallback and retry behavior

## 4. Retrieval and data

- [ ] Sources, parsers, chunking, embedding model, index, filters, reranker
- [ ] Access control: where the permission filter is applied
- [ ] Freshness: how updates and deletes reach the index

## 5. Tools and agents

- [ ] Each tool: name, risk class (read, reversible write, hard-to-reverse write), credentials, approval rule
- [ ] Loop limits: steps, time, spend; stop conditions
- [ ] State and resume behavior

## 6. Guardrails and privacy

- [ ] Input and output checks, with where each is enforced
- [ ] Personal data in prompts, logs, traces and caches; retention
- [ ] Vendors that receive data

## 7. Evaluation

- [ ] Eval datasets, graders, metrics, last run, baseline
- [ ] Regression suite and CI gate, if any
- [ ] Known failure types and where they are tracked

## 8. Release and operations

- [ ] How a prompt or model change is released and rolled back
- [ ] Monitoring: traces, dashboards, alerts, cost tracking
- [ ] Incident history and runbooks

## 9. Observations to record

Write each observation as a short entry with evidence, then classify it: defect, intended behavior, debt, or open question.

```markdown
- O-012 | defect | `app/rag/search.py::fallback_search` calls the index without the tenant filter. Evidence: lines 41-58, no `filter=` argument.
- O-013 | debt | Prompt `support_answer` is an inline string in `app/llm/answer.py::SYSTEM`; no version id logged.
- O-014 | open question | Why is temperature 0.9 for the classifier? No eval references it.
```

Do not mix defects and debt with intended behavior. When unsure, use `open question` and say what would decide it.

## 10. Output

Write `ai/system-description.md` from the template, plus `ai/observations.md` and `ai/assumptions.md`. End with counts: defects, debt, open questions, unverified statements.
