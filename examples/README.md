# Workflow Examples

Step-by-step walkthroughs that show skills and workflow commands working together on one task. [SKILLS_GUIDE.md](../SKILLS_GUIDE.md) lists what each skill does. These files show the order to run them in, the prompt to type at each step, and the kind of output to expect.

| Example | Scenario | Skills used |
| ------- | -------- | ----------- |
| [Adding Retrieval to a Policy Bot](ADDING_RETRIEVAL_TO_A_POLICY_BOT.md) | An HR policy assistant that outgrew its prompt | `ai-feature-scoper`, `ai-systems-architect`, `eval-engineer`, `rag-systems-engineer` |
| [Debugging Bad Answers in Production](DEBUGGING_BAD_ANSWERS_IN_PRODUCTION.md) | A support bot quotes an old refund window | `ai-observability-engineer`, `ai-failure-debugger`, `rag-systems-engineer`, `eval-engineer` |
| [Shipping a Prompt Change](SHIPPING_A_PROMPT_CHANGE.md) | A prompt edit that "feels better" but is not proven | `prompt-context-engineer`, `ai-claims-auditor`, `eval-engineer`, `ai-release-engineer` |

## How to read an example

Each step gives the prompt or command to paste into Claude Code, names the skill it triggers, and shows a short output excerpt. Skill names are directory names under `plugin/skills/`, so you can open the matching `SKILL.md` and check the workflow each step follows.

## How these examples were written

These are worked examples, not pasted session transcripts. The plugin has not yet been run end to end on a real project, so the scenarios, case counts and scores are invented to show the shape of the work. Each step follows the Core Workflow in that skill's `SKILL.md`.

The one exception is the output of `aisecheck.py`. Those excerpts were produced by running the script in `plugin/runtime/` on synthetic result files, so the format is exact even though the data is made up.

When you run the prompts in your own project, your wording and output will differ. The prompts, the order of skills and the checks at each step are the parts to copy.
