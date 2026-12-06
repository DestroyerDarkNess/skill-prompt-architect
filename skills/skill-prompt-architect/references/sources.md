# Sources and coverage

This skill is an independently written implementation inspired by DAIR.AI's [Prompt Engineering Guide](https://www.promptingguide.ai/), reviewed on 2026-12-06. It translates concepts into operational rules for a prompt architect; it is not an official DAIR.AI skill, a verbatim mirror of the site, or an implementation of every paper's full algorithm.

## Guide sections mapped to this package

| Source | Package coverage |
| --- | --- |
| [Introduction](https://www.promptingguide.ai/introduction), [Prompt elements](https://www.promptingguide.ai/introduction/elements), [Design tips](https://www.promptingguide.ai/introduction/tips), [LLM settings](https://www.promptingguide.ai/introduction/settings) | `prompt-design.md` and the master scaffold |
| [Prompting techniques](https://www.promptingguide.ai/techniques) | `techniques.md` — all 18 technique categories in the index |
| [AI agents](https://www.promptingguide.ai/agents), [Context engineering](https://www.promptingguide.ai/agents/context-engineering), [Function calling](https://www.promptingguide.ai/agents/function-calling) | `context-agents.md` |
| [Optimizing prompts](https://www.promptingguide.ai/guides/optimizing-prompts), [Reasoning LLMs](https://www.promptingguide.ai/guides/reasoning-llms), [Context engineering guide](https://www.promptingguide.ai/guides/context-engineering-guide) | `prompt-design.md`, `evaluation.md`, `context-agents.md` |
| [Applications](https://www.promptingguide.ai/applications), [Prompt Hub](https://www.promptingguide.ai/prompts) | `domain-playbooks.md` and original examples; application patterns rather than reproduced tutorials |
| [Risks and misuses](https://www.promptingguide.ai/risks), [Adversarial prompting](https://www.promptingguide.ai/risks/adversarial) | `evaluation.md` and data-boundary rules |
| [Models](https://www.promptingguide.ai/models) and research findings | Model-class adaptation and evidence-driven evaluation; no static model capability claims |
| [Agent Skills specification](https://agentskills.io/specification) | Package structure and progressive disclosure |
| [Vercel skills CLI](https://github.com/vercel-labs/skills/blob/main/docs/commands.md) | Discovery and README installation instructions |

The guide also indexes papers, notebooks, tools, datasets and further reading. These are research resources, not instructions to activate indiscriminately. Use the current primary source when a particular paper, model, tool, dataset, or tutorial is essential. The skill does not bundle those external resources or need the guide online for ordinary prompt generation. Research techniques that require training, repeated sampling, external data, or custom runtimes are clearly distinguished from textual approximations. No empirical performance claims are made for this skill.
