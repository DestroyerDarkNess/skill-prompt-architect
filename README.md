# Skill Prompt Architect

**v3.3.0** — An Agent Skills-compatible prompt architect for transforming a rough idea into a task-specific, copy-paste-ready prompt, grounded in the skills actually available to the target agent.

## Installation

After publishing this version to the repository, install directly from GitHub using the [Vercel Skills CLI](https://github.com/vercel-labs/skills).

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

Compatible with Windows, Linux, and macOS. No additional repository dependencies are required. Optional adaptive memory uses Python 3.9+ (standard library only).

## How to Use It

In your agent's chat, explicitly request the skill or describe your task.

For example:

> Use the `skill-prompt-architect` skill. Create a prompt to build a modular, OpenAI v1-compatible Rust API with integration tests, using my installed skills. I want to approve the plan first.

> Create a prompt to implement a new endpoint right now in my existing FastAPI project. Respect the repository's architecture and select only my relevant skills.

> Improve this prompt for generating jewelry product images from references while preserving the piece's design and materials. Do not generate the images yet.

The skill identifies your available capabilities, selects prompt engineering methods, and produces a ready-to-use **Master Prompt**, followed by the selected skills, coverage map and relevant gaps. Skills are selected for downstream activation, not claimed to have been executed.

It does not execute the underlying task or install other skills. Output adapts to the language of your request; internal instructions are in English to preserve portability across agents.

## Selection Profiles

| Profile | Default use | Behavior |
| --- | --- | --- |
| Minimal | Small edits, simple tasks | Cover material capabilities without unnecessary stages. |
| Balanced | Normal features and multi-step work | Match specialists independently to material capabilities. |
| Comprehensive | New software, complex integrations, substantial redesign | Assess all applicable engineering dimensions, retain complementary specialists, audit exclusions and activate progressively. |

For example:

> Create a prompt for a new Python/FastAPI REST API. Use Comprehensive coverage, including language, ecosystem, framework, architecture, modularity, code quality, testing and review. Execute immediately after a short design plan.

Exactly one profile is selected automatically unless you specify one. In Full, a small greenfield API is Comprehensive with lightweight design depth, not a hybrid profile. Restored Light uses the original v2.1 profile defaults: Comprehensive for greenfield software, Balanced for ordinary features, Minimal for narrow edits. The architect first identifies required capabilities, then checks the actual installed inventory for specialists. It will not exclude a language specialist merely because a framework specialist is available, or skip architecture because the public contract is already defined. It avoids genuine duplication by comparing actual instructions, and requires explicit fallbacks when no compatible skill is available. It does not install additional skills automatically.

## What's New in v3.3.0 — Restored v2.1 Light and independent Full

Choose a mode in your request, without installing a second skill:

| Mode | Selection behavior | Recommended use |
|---|---|---|
| **Light** | Original v2.1 workflow and reference files, independently routed; prioritize material coverage and compatible specialists, with a small regression guard. | Everyday projects, idiomatic modular code, coherent toolchain and delegated implementation choices. |
| **Full** (default) | Original v3.0 strict specialist coverage: retain distinct applicable specialists, independently search architecture/module design, require full evidence for equivalence. | Complex projects and exhaustive specialist coverage. |

> Use skill-prompt-architect in Light mode to create a prompt for a new FastAPI API. Keep it modular, use the best compatible skills, and execute immediately after a brief plan.

> Use skill-prompt-architect in Full mode to create a prompt for a new Rust service with comprehensive engineering coverage.

Mode is separate from Minimal/Balanced/Comprehensive profiles, design depth, and the opt-in memory levels. Light restores the v2.1 Comprehensive default for new projects and never waives testing, architecture/design deliverables, security or verification. It is not a hard skill-count cap. Full remains the default for backward compatibility. A one-time mode request never changes preferences. With memory explicitly enabled, save a default using:

```bash
python scripts/evolution.py set-pref selection_mode Light
python scripts/evolution.py context --domain software --stack python fastapi --selection-mode Light
```

Use `set-pref selection_mode Full` to change the saved mode, or `forget-pref selection_mode` to restore the default. Strategies and reflections are separated by mode; existing v3.0 runs remain Full and the database stays compatible. No automatic source edits or memory activation.

Light runs the actual archived v2.1 instruction body, eight original reference files and original template in `profiles/light-v2.1/`. It does not load the v3.2 Light policy or Full gates. Its [compatibility guard](skills/skill-prompt-architect/profiles/light-compatibility.md) protects modular package organization, independent functional services, semantic correctness and conflict resolution without creating a new minimization algorithm. Full runs its existing workflow in `full-workflow.md`. The old strict-Light ledger remains available only for historical compatibility; it is not a gate for restored Light.

Memory stays opt-in. Earlier Light runs are kept in SQLite but excluded from restored Light strategy/reflection retrieval; confirmed preferences and Full history remain usable. New Light runs are tagged automatically. This prevents the previous minimalizing strategy from being reapplied through memory.

Actual code depends on the model, task, inventory, context and execution. This is a restoration of the exact v2.1 instruction baseline, not a guarantee of the same output or a measured quality improvement. The original v2.1 output selected ten skills, not just one.

## What's New in v3.0.0 — Adaptive Evolution

All 18 prompting techniques and v2.2.0 gates are retained. Optional persistent learning now supports scoped user preferences, feedback-linked experiences, evidence-gated strategy recommendations and review-only source improvement proposals. It works across domains and stacks, not just software. No raw prompts, source code, secrets or command output are stored; no network or background processes are required.

### Enable and use adaptive memory

Memory is off by default. In your agent chat:

> Enable local adaptive memory for skill-prompt-architect in strategy mode. Remember that I prefer modular code and comprehensive tests for software projects.

> Remember that for Python I prefer pyproject.toml and strict typing.

> Create a prompt for a new FastAPI project using my preferences and verified installed skills.

> Record positive feedback for run ID <ID>: the generated API was exceptional. I have not supplied test evidence.

The agent resolves the installed skill directory and runs the bundled Python CLI. If Python or local file access is unavailable, prompt generation still works without persistence. For direct CLI access, change to the installed skill directory (often `~/.agents/skills/skill-prompt-architect`; use the actual installation path):

```bash
python scripts/evolution.py status
python scripts/evolution.py enable --mode strategy
python scripts/evolution.py set-pref architecture modular --domain software
python scripts/evolution.py set-pref testing comprehensive
python scripts/evolution.py set-pref project_configuration pyproject.toml --language python
python scripts/evolution.py context --domain software --stack python fastapi
```

On Windows replace `python` with `py -3` if needed. Modes: `memory` (preferences/experiences), `strategy` (also recommends strategies based on evidence), `proposal` (also records review-only improvement proposals). Use `disable` to stop learning and retrieval; `export` to inspect all records; `backup` with a private destination; `forget-pref`, `forget-run` or `forget-project` for selective deletion; `reset --confirm` to clear logical records and turn memory off. External copies must be removed separately. Use `--help` or see `evolution/memory-management.md` in the installed skill for exact commands.

Data is stored locally at `~/.agents/memory/skill-prompt-architect/memory.sqlite3`, outside the Git repo and installed skill. Updates preserve it if that directory is retained. SQLite provides transactions; data is not encrypted by this package. Strategy recommendations require repeated outcomes and observed checks; positive user feedback alone cannot promote a strategy. No source modifications are made automatically, including in proposal mode. The CLI validates declared metadata, not downstream truth or LLM compliance. Current instructions and all mandatory coverage gates outrank learned preferences. Never place the database or its exports in Git.

## What's New in v2.2.0

- Enforces one selection profile and separates capability coverage from implementation depth.
- Requires independent architecture and codebase-design specialist searches; partial overlap cannot justify omission.
- Requires skill-body evidence for exclusions, provisional selection when inspection is unavailable, and risk-based security coverage.
- Audits technical specificity, requirement traceability and pre-design activation without forcing complex architectures.
- Adds a dependency-free optional ledger checker and executable regression tests for declared selection/activation consistency.
- Preserves all 18 prompting techniques and v2.1.0 coverage dimensions.

## What's New in v2.1.0

- Replaced global skill-count minimization with coverage-first selection and evidence-based redundancy checks.
- Added a dedicated software engineering playbook with 22 capability dimensions, including independent architecture, modularity, language, ecosystem, framework and quality checks.
- Added a mandatory design gate for new software: architecture rationale, module responsibilities, dependency direction, interfaces and test boundaries. Immediate execution does not require an extra approval wait.
- Added explicit progressive skill activation, independent code review and a coverage audit that cannot be waived by a high prompt-quality score.
- Added regression scenarios for the Python/FastAPI case and other stacks; fixed the validator for GitHub installation commands.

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
│       ├── SKILL.md            # mode dispatcher + shared memory
│       ├── full-workflow.md    # existing Full workflow
│       ├── profiles/
│       │   ├── light-compatibility.md
│       │   └── light-v2.1/     # original workflow, references, assets
│       ├── scripts/
│       │   ├── audit_plan.py
│       │   └── evolution.py
│       ├── evolution/
│       │   ├── self-evolution.md
│       │   ├── user-preferences.md
│       │   ├── adaptive-prompting.md
│       │   ├── experience-learning.md
│       │   ├── feedback-evaluation.md
│       │   ├── strategy-optimization.md
│       │   └── memory-management.md
│       ├── assets/
│       │   └── master-prompt.md
│       └── references/
│           ├── prompt-design.md
│           ├── techniques.md
│           ├── skill-discovery.md
│           ├── context-agents.md
│           ├── evaluation.md
│           ├── domain-playbooks.md
│           ├── software-engineering.md
│           ├── selection-modes.md
│           ├── selection-gates.md
│           ├── audit-ledger.md
│           └── sources.md
└── tests/
    ├── validate.py
    ├── test_audit.py
    ├── test_evolution.py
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
python -m unittest discover -s tests -p "test_*.py"
```

On Windows:

```powershell
py -3 tests/validate.py
py -3 -m unittest discover -s tests -p "test_*.py"
```

This check verifies frontmatter, references, all 18 technique entries, engineering capability dimensions, coverage-audit directives, and GitHub installation commands. No third-party Python dependencies are required.

The executable tests exercise synthetic ledgers, including mode-specific exclusions, profile ambiguity, missing architecture, partial equivalence, unverified names, risk-based security and activation ordering. The optional checker is documented in `skills/skill-prompt-architect/references/audit-ledger.md`. Adaptive CLI tests use isolated temporary databases and test persistence, preference scope, feedback, promotion, privacy boundaries and proposal lifecycle. Neither suite validates actual LLM compliance or semantic truth.

The cases in `tests/scenarios.md` are manual behavioral regression tests to run in your agent against controlled inventories; they do not represent previously measured LLM results. The validator cannot prove that an LLM will follow the instructions.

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

## Light versus Full regression reference

See [tests/mode-regression.md](tests/mode-regression.md) for a normalized comparison of the supplied v2.1 and v3.0 API prompts and manual evaluation criteria for the same task. The automated suite checks declared scope and conflict decisions, the archived baseline hashes, and memory isolation, not LLM-generated code. Compare both modes with the same model, inventory, input and execution environment before claiming code-quality improvement.
