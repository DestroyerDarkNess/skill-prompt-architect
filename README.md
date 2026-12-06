# Skill Prompt Architect

**v2.0.0** — An Agent Skills-compatible prompt architect for transforming a rough idea into a task-specific, copy-paste-ready prompt, grounded in the skills actually available to the target agent.

## Installation

Install directly from GitHub using the [Vercel Skills CLI](https://github.com/vercel-labs/skills).

### Quick Installation

```bash
npx skills@latest add DestroyerDarkNess/skill-prompt-architect
```

The interactive installer allows you to select your preferred agents and installation scope.

### Global Installation

Install the skill globally for all supported agents detected on your system:

```bash
npx skills@latest add DestroyerDarkNess/skill-prompt-architect -g -y
```

### Install for a Specific Agent

**OpenCode**

```bash
npx skills@latest add DestroyerDarkNess/skill-prompt-architect -g -a opencode -y
```

**Codex**

```bash
npx skills@latest add DestroyerDarkNess/skill-prompt-architect -g -a codex -y
```

**Claude Code**

```bash
npx skills@latest add DestroyerDarkNess/skill-prompt-architect -g -a claude-code -y
```

**Cursor**

```bash
npx skills@latest add DestroyerDarkNess/skill-prompt-architect -g -a cursor -y
```

### Install for Multiple Agents

```bash
npx skills@latest add DestroyerDarkNess/skill-prompt-architect -g -a opencode -a codex -a claude-code -a cursor -y
```

### Project-Level Installation

Run the following command from your project's root directory:

```bash
npx skills@latest add DestroyerDarkNess/skill-prompt-architect
```

Select project-level installation when prompted.

### Verify Installation

```bash
npx skills@latest list -g
```

For a specific agent:

```bash
npx skills@latest list -g -a opencode
```

### Update

Check for available skill updates:

```bash
npx skills@latest check
```

Update installed skills:

```bash
npx skills@latest update
```

### Uninstall

```bash
npx skills@latest remove skill-prompt-architect -g
```

### Requirements

- Node.js and npm/npx compatible with the latest Skills CLI.
- An Agent Skills-compatible AI agent.
- Internet access during installation.

Compatible with Windows, Linux, and macOS. No additional repository dependencies are required.

## How to Use It

In your agent's chat, explicitly request the skill or describe your task.

For example:

> Use the `skill-prompt-architect` skill. Create a prompt to build a modular, OpenAI v1-compatible Rust API with integration tests, using my installed skills. I want to approve the plan first.

> Create a prompt to implement a new endpoint right now in my existing FastAPI project. Respect the repository's architecture and select only my relevant skills.

> Improve this prompt for generating jewelry product images from references while preserving the piece's design and materials. Do not generate the images yet.

The skill identifies your available capabilities, selects prompt engineering methods, and produces a ready-to-use **Master Prompt**, followed by the selected skills and relevant gaps.

It does not execute the underlying task or install other skills. Output adapts to the language of your request; internal instructions are in English to preserve portability across agents.

## Features

- 18 prompting techniques from the DAIR.AI Prompt Engineering Guide, with selection criteria, implementation guidance, and limitations.
- Context engineering, retrieval, tools, workflows, agents, and handoffs.
- Global and local skill inventory discovery, duplicate-name resolution, availability checks, and relevance-based selection.
- Adaptation for reasoning models, small local models, tool-using agents, and multimodal models.
- Generation, review, audit, orchestration, and template modes.
- Task-specific planning and execution gates.
- Rubric-based evaluation, mandatory checks, acceptance criteria, prompt injection control, and uncertainty reporting.
- On-demand references: the agent loads the core instructions and relevant modules instead of an entire encyclopedia.

## Structure

```text
skill-prompt-architect/
├── README.md
├── .gitignore
├── skills/
│   └── skill-prompt-architect/
│       ├── SKILL.md
│       ├── assets/
│       │   └── master-prompt.md
│       └── references/
│           ├── prompt-design.md
│           ├── techniques.md
│           ├── skill-discovery.md
│           ├── context-agents.md
│           ├── evaluation.md
│           ├── domain-playbooks.md
│           └── sources.md
└── tests/
    ├── validate.py
    └── scenarios.md
```

## Validation

Clone the repository:

```bash
git clone https://github.com/DestroyerDarkNess/skill-prompt-architect.git
cd skill-prompt-architect
```

Run the structural validation tests using Python 3:

```bash
python tests/validate.py
```

On Windows:

```powershell
py -3 tests/validate.py
```

This check verifies frontmatter, references, technique coverage, and required files. No third-party Python dependencies are required.

The cases in `tests/scenarios.md` are manual behavioral tests to run in your agent against controlled inventories; they do not represent previously measured LLM results.

To inspect the skills available in this repository without installing them:

```bash
npx skills@latest add DestroyerDarkNess/skill-prompt-architect --list
```

## Design and Limitations

This skill is neither a trained optimizer nor an autonomous inference engine. It applies prompting techniques as prompt-construction rules and specifies their real requirements when needed.

Methods such as APE, Self-Consistency, Active-Prompt, ToT, or RAG require additional components to execute fully; mentioning their names does not claim those executions occurred.

Generation is not mathematically deterministic, although selection is guided by explicit rules and tie-breakers.

If inventory access is unavailable, the skill still produces a useful prompt without inventing skill names.

## References

Original implementation based on concepts from:

- [DAIR.AI Prompt Engineering Guide](https://www.promptingguide.ai/)
- [Agent Skills Specification](https://agentskills.io/specification)
- [Vercel Skills CLI](https://github.com/vercel-labs/skills)

See `skills/skill-prompt-architect/references/sources.md` for the coverage map.

This is not a mirror of the full Prompt Engineering Guide and does not include its datasets, papers, or notebooks.

## Repository

[github.com/DestroyerDarkNess/skill-prompt-architect](https://github.com/DestroyerDarkNess/skill-prompt-architect)