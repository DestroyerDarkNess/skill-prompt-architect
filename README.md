# Skill Prompt Architect

**v2.0.0** — An Agent Skills-compatible prompt architect for transforming a rough idea into a task-specific, copy-paste-ready prompt, grounded in the skills actually available to the target agent.

## Installation

Requirements: Node.js 22.20 or later (per the current `skills` documentation), npm/npx, and a compatible agent. The command is `npx skills@latest` (plural, with `@latest`). You do not need to install any dependencies from this repository itself.

### Windows / PowerShell (from ZIP)

Extract the archive and change into the directory containing this README. For example:

```powershell
Expand-Archive -Path "$env:USERPROFILE\Downloads\skill-prompt-architect.zip" -DestinationPath "$env:USERPROFILE\Downloads\prompt-architect-src" -Force
Set-Location "$env:USERPROFILE\Downloads\prompt-architect-src\skill-prompt-architect"
```

Check which skill the repository contains without installing it:

```powershell
npx skills@latest add . --list
```

Install globally for OpenCode:

```powershell
npx skills@latest add . --skill skill-prompt-architect -g -a opencode --copy
npx skills@latest list -g -a opencode
```

`--copy` avoids relying on symlinks on Windows. If you already have an earlier version with the same name, review the installer prompts before replacing it and keep a backup if you have custom modifications. You can omit `--copy` if you prefer the CLI's default linking behavior.

To install only in the current project, run from that project's root directory (replace the path with the actual location of the extracted repository):

```powershell
npx skills@latest add "$env:USERPROFILE\Downloads\prompt-architect-src\skill-prompt-architect" --skill skill-prompt-architect -a opencode
```

### Linux / macOS

From the extracted repository:

```sh
npx skills@latest add . --skill skill-prompt-architect -g -a opencode
npx skills@latest list -g -a opencode
```

### Codex or Other Agents

```sh
npx skills@latest add . --skill skill-prompt-architect -g -a codex
npx skills@latest add . --skill skill-prompt-architect -g -a claude-code
```

Use your agent's identifier. To install for multiple agents at once, use `-a opencode -a codex`. Restart the agent session if its catalog does not refresh automatically.

### From GitHub (after publishing your repository)

```sh
npx skills@latest add YOUR_USERNAME/skill-prompt-architect --skill skill-prompt-architect -g -a opencode
```

`YOUR_USERNAME` is a placeholder, not an existing repository. This ZIP does not publish or create a remote repository. You can initialize Git with `git init` and publish it yourself if you wish.

## How to Use It

In your agent's chat, explicitly request the skill or describe your task. For example:

> Use the `skill-prompt-architect` skill. Create a prompt to build a modular, OpenAI v1-compatible Rust API with integration tests, using my installed skills. I want to approve the plan first.

> Create a prompt to implement a new endpoint right now in my existing FastAPI project. Respect the repository's architecture and select only my relevant skills.

> Improve this prompt for generating jewelry product images from references while preserving the piece's design and materials. Do not generate the images yet.

The skill identifies your available capabilities, selects prompt engineering methods, and produces a ready-to-use **Master Prompt**, followed by the selected skills and relevant gaps. It does not execute the underlying task or install other skills. If you only want the prompt, say so. Output adapts to the language of your request; internal instructions are in English to preserve portability across agents.

## What Makes This Version Different

- 18 prompting techniques from the DAIR.AI index, with selection criteria, implementation guidance, and limits.
- Context engineering, retrieval, tools, workflows, agents, and handoffs.
- Global and local inventory discovery, duplicate-name resolution, availability checks, and relevance-based selection.
- Adaptation for reasoning models, small local models, tool-using agents, and multimodal models.
- Generation, review, audit, orchestration, and template modes; goal-appropriate gates.
- Rubric-based evaluation, mandatory checks, acceptance criteria, injection control, and uncertainty reporting.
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

Optional, from the repository root, using Python 3 with no third-party dependencies:

```sh
python tests/validate.py
```

On Windows you can also run `py -3 tests/validate.py`. This check is structural: it verifies frontmatter, references, technique coverage, and required files. The cases in `tests/scenarios.md` are manual behavioral tests to run in your agent against controlled inventories; they do not represent previously measured LLM results. To validate the actual installation, run `npx skills@latest add . --list`, install the skill, and inspect the agent's catalog.

## Design and Limitations

This skill is neither a trained optimizer nor an autonomous inference engine. It applies prompting techniques as prompt-construction rules and specifies their real requirements when needed. Methods such as APE, Self-Consistency, Active-Prompt, ToT, or RAG require additional components to execute fully; mentioning their names does not claim those executions occurred. Generation is not mathematically deterministic, though selection is guided by explicit rules and tie-breakers. If inventory access is unavailable, the skill still produces a useful prompt without inventing skill names.

## References

Original implementation based on concepts from the [DAIR.AI Prompt Engineering Guide](https://www.promptingguide.ai/), [Agent Skills Specification](https://agentskills.io/specification), and the [Vercel skills CLI](https://github.com/vercel-labs/skills). See `skills/skill-prompt-architect/references/sources.md` for the coverage map. This is not a mirror of the full site and does not include its datasets, papers, or notebooks.
