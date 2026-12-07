<div align="center">

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="assets/readme/hero-dark.svg" />
    <img src="assets/readme/hero-light.svg" alt="Skill Prompt Architect — Turn ideas into precise, skill-aware prompts. 18 prompting techniques, 22 engineering dimensions, 2 independent workflows, 3 selection profiles." width="100%" />
  </picture>
</p>

[![Version](https://img.shields.io/badge/version-3.3.0-18181b?style=flat)](#release-highlights)
[![Agent Skills](https://img.shields.io/badge/Agent%20Skills-compatible-0969da?style=flat)](https://agentskills.io/specification)
[![Stars](https://img.shields.io/github/stars/DestroyerDarkNess/skill-prompt-architect?style=flat&logo=github)](https://github.com/DestroyerDarkNess/skill-prompt-architect/stargazers)
[![Issues](https://img.shields.io/github/issues/DestroyerDarkNess/skill-prompt-architect?style=flat)](https://github.com/DestroyerDarkNess/skill-prompt-architect/issues)

[Getting Started](#getting-started) · [Light & Full](#two-modes-one-skill) · [Usage](#usage) · [Adaptive Memory](#adaptive-memory) · [Validation](#validation)

</div>

---

Skill Prompt Architect is an [Agent Skills](https://agentskills.io/specification)-compatible prompt architect that transforms rough ideas into structured, copy-paste-ready instructions for AI agents. It discovers the skills actually available in your environment, selects relevant specialists, resolves overlapping instructions, and builds a prompt tailored to your task.

Instead of asking your agent to follow every possible best practice, give it a coherent engineering strategy, clear requirements, and a verifiable definition of done.

## Two Modes, One Skill

Choose the engineering approach that fits your task. Both modes preserve quality, correctness, modularity, testing, security, and verification. They differ in how they select specialists and specify the work.

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="assets/readme/modes-dark.svg" />
    <img src="assets/readme/modes-light.svg" alt="Light: original v2.1 pragmatic engineering. Full: modern v3.x comprehensive engineering, default. Both cover quality, testing and verification." width="100%" />
  </picture>
</p>

<p align="center">
  <a href="skills/skill-prompt-architect/profiles/light-v2.1/workflow.md"><strong>Explore the Light workflow</strong></a> &nbsp;·&nbsp;
  <a href="skills/skill-prompt-architect/full-workflow.md"><strong>Explore the Full workflow</strong></a>
</p>

<details>
<summary>Read the mode cards as text</summary>

<table>
  <tr>
    <td width="50%" valign="top">
      <h2>⚡ Light</h2>
      <p><img src="https://img.shields.io/badge/ENGINE-Original%20v2.1-0d9488?style=flat" alt="Original v2.1 engine" /></p>
      <h3>Pragmatic engineering</h3>
      <p>Build maintainable, idiomatic software with a coherent architecture and room for the implementation agent to make sound technical decisions.</p>
      <ul>
        <li>Material capability coverage and compatible specialists</li>
        <li>Evidence-based overlap and conflict resolution</li>
        <li>Modular, proportional architecture</li>
        <li>Coherent tooling and delegated implementation choices</li>
        <li>Relevant tests and real verification</li>
      </ul>
      <p><strong>Best for</strong><br />Everyday projects, new applications, focused features, and maintainable codebases.</p>
      <p><a href="skills/skill-prompt-architect/profiles/light-v2.1/workflow.md">Explore the Light workflow</a></p>
    </td>
    <td width="50%" valign="top">
      <h2>▦ Full</h2>
      <p><img src="https://img.shields.io/badge/ENGINE-Modern%20v3.x-475569?style=flat" alt="Modern v3.x engine" /> <img src="https://img.shields.io/badge/default-18181b?style=flat" alt="Default mode" /></p>
      <h3>Comprehensive engineering</h3>
      <p>Build detailed technical specifications with independent specialist coverage and deeper architectural, implementation, and verification guidance.</p>
      <ul>
        <li>Strict coverage of distinct applicable specialists</li>
        <li>Independent architecture and codebase-design searches</li>
        <li>Explicit contracts and architectural decisions</li>
        <li>Detailed risk, testing, and coverage audits</li>
        <li>Progressive activation and traceable verification</li>
      </ul>
      <p><strong>Best for</strong><br />Complex systems, substantial integrations, demanding requirements, and exhaustive specialist coverage.</p>
      <p><a href="skills/skill-prompt-architect/full-workflow.md">Explore the Full workflow</a></p>
    </td>
  </tr>
</table>

</details>

> [!IMPORTANT]
> Light is not a reduced-quality or minimalist mode. It restores the actual v2.1 workflow, references, and master-prompt template. Full retains the modern strict-coverage workflow. Neither mode has a fixed skill-count limit, and both support optional adaptive memory.

### At a glance

| | Light | Full |
| --- | --- | --- |
| Selection | Pragmatic, coverage-first | Strict, independently audited |
| Specialist overlap | Prioritize material contributions | Require evidence of full equivalence for exclusions |
| Architecture | Proportional, implementation decisions delegated | Explicit architecture and codebase-design analysis |
| Prompt detail | Task-specific, with room for implementation choices | Detailed contracts and engineering guidance |
| Quality, testing, security | Required where applicable | Required where applicable |
| Adaptive memory | Supported | Supported |
| Default on installation | No | Yes |

## Getting Started

Install directly from GitHub using the [Vercel Skills CLI](https://github.com/vercel-labs/skills).

```bash
npx skills@latest add DestroyerDarkNess/skill-prompt-architect
```

The interactive installer lets you choose your agent and installation scope. Run it from your project's root to install at project level, or select global installation for use across projects.

### Supported agents

OpenCode · Codex · Claude Code · Cursor · other Agent Skills-compatible hosts

<details>
<summary><strong>Install globally or for a specific agent</strong></summary>

<br />

| Agent / scope | Command |
| --- | --- |
| All detected supported agents | `npx skills@latest add DestroyerDarkNess/skill-prompt-architect -g -y` |
| OpenCode | `npx skills@latest add DestroyerDarkNess/skill-prompt-architect -g -a opencode -y` |
| Codex | `npx skills@latest add DestroyerDarkNess/skill-prompt-architect -g -a codex -y` |
| Claude Code | `npx skills@latest add DestroyerDarkNess/skill-prompt-architect -g -a claude-code -y` |
| Cursor | `npx skills@latest add DestroyerDarkNess/skill-prompt-architect -g -a cursor -y` |

Install for multiple agents:

```bash
npx skills@latest add DestroyerDarkNess/skill-prompt-architect -g -a opencode -a codex -a claude-code -a cursor -y
```

</details>

<details>
<summary><strong>Verify, update, or uninstall</strong></summary>

<br />

```bash
# Verify global installation
npx skills@latest list -g

# Verify installation for OpenCode
npx skills@latest list -g -a opencode

# Check for updates
npx skills@latest check

# Update installed skills
npx skills@latest update

# Uninstall globally
npx skills@latest remove skill-prompt-architect -g

# Inspect this repository's skills without installing
npx skills@latest add DestroyerDarkNess/skill-prompt-architect --list
```

</details>

### Requirements

- Node.js and npm/npx compatible with the latest Skills CLI; internet access for installation.
- An Agent Skills-compatible agent.
- Python 3.9+ (standard library only) for optional adaptive memory.

Compatible with Windows, Linux, and macOS. No additional repository dependencies or dedicated API keys are required to use the skill itself.

## Usage

Ask your agent to use `skill-prompt-architect`, describe your task, and optionally specify Light or Full. You do not need to install a second skill.

### Light mode

```text
Use skill-prompt-architect in Light mode.
Create a prompt for a modular Python API with FastAPI that returns the
local date, time, and current weather for any country.
Select the best compatible installed skills and keep the design proportional.
```

### Full mode

```text
Use skill-prompt-architect in Full mode.
Create a prompt for a new OpenAI v1-compatible Rust service with integration
tests, comprehensive engineering coverage, explicit architecture decisions,
and verifiable acceptance criteria. I want to approve the plan first.
```

<details>
<summary><strong>More examples</strong></summary>

<br />

**Existing codebase**

> Create a prompt to implement a new endpoint right now in my existing FastAPI project. Respect the repository's architecture and select only my relevant installed skills.

**Creative and multimodal tasks**

> Improve this prompt for generating jewelry product images from references while preserving the piece's design and materials. Do not generate the images yet.

**Prompt audit**

> Use skill-prompt-architect to review my existing prompt. Identify missing requirements, conflicting instructions, unverified skill names, and weak acceptance criteria.

</details>

### What you receive

| Output | Purpose |
| --- | --- |
| **Master Prompt** | A task-specific, ready-to-use prompt for the execution agent. |
| **Selected Skills** | Verified skill names, roles, and downstream activation phases. |
| **Coverage & Gaps** | Applicable capabilities, assumptions, missing specialists, and explicit fallbacks. |
| **Acceptance criteria** | Concrete checks for determining whether the task is complete. |

The skill generates instructions; it does not execute the underlying task or automatically install other skills. Selected skills are recommended for downstream activation, not claimed to have been executed. Output adapts to the language of your request; the skill's internal instructions are in English.

## How It Works

```mermaid
flowchart TD
    A[User idea or existing prompt] --> B[Discover available skills and task context]
    M[Optional local memory] -. Preferences and relevant experience .-> B
    B --> C{Selection mode}
    C -->|Light| L[Original v2.1 workflow]
    C -->|Full| F[Modern v3.x workflow]
    L --> Q[Mode-specific evaluation and coverage checks]
    F --> Q
    Q --> P[Master prompt and selected skills]
    P --> E[Downstream agent execution]
    E -. Explicit feedback and evidence .-> M
```

The architect identifies requirements and available capabilities, inspects relevant skill instructions, selects suitable prompting techniques, resolves conflicts, and defines a task-specific workflow. The execution agent activates the selected specialists at the appropriate stages.

### Selection profiles

Profiles are independent of Light and Full. They control capability coverage, not architectural complexity, prompt length, or memory level.

| Profile | Typical use | Selection intent |
| --- | --- | --- |
| Minimal | Narrow edits and simple tasks | Cover material capabilities without unnecessary stages. |
| Balanced | Ordinary features and multi-step work | Match specialists to independently relevant capabilities. |
| Comprehensive | New software, complex integrations, substantial redesign | Assess all applicable engineering dimensions, with progressive activation. |

One profile is selected for the task unless explicitly specified. Light restores the original v2.1 defaults (Comprehensive for greenfield software, Balanced for ordinary features, Minimal for narrow edits). Full also uses Comprehensive for new software, even when the appropriate design depth is lightweight.

### Core capabilities

| Capability | Description |
| --- | --- |
| Prompt engineering | 18 techniques from the DAIR.AI guide, selected by task and model capabilities. |
| Skill discovery | Global and local inventory, availability checks, duplicate-name resolution, and relevance-based selection. |
| Context engineering | Retrieval, tools, agents, workflows, handoffs, and relevant context selection. |
| Engineering coverage | 22 capability dimensions, including language, ecosystem, framework, architecture, modularity, quality, security, testing, and review. |
| Model adaptation | Reasoning models, small local models, tool-using agents, and multimodal models. |
| Quality gates | Rubric-based evaluation, planning and execution gates, risk-based security, uncertainty reporting, and acceptance criteria. |
| Task workflows | Generation, review, audit, orchestration, and template workflows, with references loaded on demand. |

See [prompting techniques](skills/skill-prompt-architect/references/techniques.md), [software engineering](skills/skill-prompt-architect/references/software-engineering.md), and [evaluation](skills/skill-prompt-architect/references/evaluation.md) for the modern workflow's detailed guidance.

## Adaptive Memory

An optional local learning layer personalizes future prompts using confirmed preferences, feedback-linked experiences, and evidence-supported strategies. It works across languages, stacks, and domains, and requires no external database, embeddings, paid APIs, or background process.

**Memory is disabled by default.** Enable it explicitly in your agent chat:

> Enable local adaptive memory for skill-prompt-architect in strategy mode. Remember that I prefer modular code, strict typing, and comprehensive tests.

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="assets/readme/memory-dark.svg" />
    <img src="assets/readme/memory-light.svg" alt="Memory: preferences and experiences. Strategy: evidence-supported recommendations. Proposal: review-only improvements, no automatic source edits." width="100%" />
  </picture>
</p>

<details>
<summary>Learning levels in text</summary>

<table>
  <tr>
    <td width="33%" valign="top"><h3>01 · Memory</h3><p>Stores scoped preferences and experiences for future tasks.</p></td>
    <td width="33%" valign="top"><h3>02 · Strategy</h3><p>Also recommends strategies supported by repeated outcomes and observed checks.</p></td>
    <td width="33%" valign="top"><h3>03 · Proposal</h3><p>Also records review-only proposals for improving the skill. Never edits source automatically.</p></td>
  </tr>
</table>

</details>

### Personalize your workflow

> Remember that for Python I prefer pyproject.toml and strict typing.

> Save Light as my default selection mode. Use Full only when I explicitly request it.

> Record positive feedback for run ID &lt;ID&gt;: the generated API was exceptional. I have not supplied test evidence.

One-time mode requests never change saved preferences. A persistent default requires enabled memory. Strategies and reflections are isolated by selection mode; older Light experiences are retained but excluded from the restored Light strategy/reflection retrieval. Confirmed preferences and Full history remain available.

<details>
<summary><strong>CLI commands and memory management</strong></summary>

<br />

The agent resolves the actual installed skill directory and runs the bundled CLI. For direct use, change to that directory (often `~/.agents/skills/skill-prompt-architect`):

```bash
python scripts/evolution.py status
python scripts/evolution.py enable --mode strategy
python scripts/evolution.py set-pref architecture modular --domain software
python scripts/evolution.py set-pref testing comprehensive
python scripts/evolution.py set-pref project_configuration pyproject.toml --language python
python scripts/evolution.py context --domain software --stack python fastapi
```

Set or inspect a default selection mode:

```bash
python scripts/evolution.py set-pref selection_mode Light
python scripts/evolution.py context --domain software --stack python fastapi --selection-mode Light
python scripts/evolution.py set-pref selection_mode Full
python scripts/evolution.py forget-pref selection_mode
```

On Windows, replace `python` with `py -3` if needed. Additional commands: `disable` stops learning and retrieval; `export` inspects records; `backup` creates a copy at a private destination; `forget-pref`, `forget-run`, and `forget-project` selectively delete records; `reset --confirm` clears logical records and turns memory off. External copies must be removed separately.

Use `python scripts/evolution.py --help` or see the [memory management reference](skills/skill-prompt-architect/evolution/memory-management.md) for exact command arguments. If Python or local file access is unavailable, prompt generation works without persistence.

</details>

### Privacy and learning boundaries

The SQLite database lives outside the repository and installed skill:

```text
~/.agents/memory/skill-prompt-architect/memory.sqlite3
```

Updates preserve memory if this directory is retained. No raw prompts, source code, secrets, or command output are stored. SQLite provides transactions but this package does not encrypt the database. Keep the database and its exports out of Git.

Positive feedback alone cannot promote a strategy: repeated outcomes and observed checks are required. Current instructions and mandatory coverage requirements outrank learned preferences. No automatic source modifications, model training, or memory activation take place. The CLI validates declared metadata, not downstream truth or LLM compliance.

## Release Highlights

**v3.3.0** — Restored Light, independent Full.

The Light dispatcher uses the actual archived v2.1 instruction body, eight original reference files, and original master-prompt template in [`profiles/light-v2.1/`](skills/skill-prompt-architect/profiles/light-v2.1/). It does not load the previous strict-Light policy or Full gates. A [small compatibility guard](skills/skill-prompt-architect/profiles/light-compatibility.md) protects modularity, independent functional services, semantic correctness, and conflict resolution without creating a new minimization algorithm. Full remains the default for backward compatibility. Older v3.0 runs remain Full and the SQLite database stays compatible.

<details>
<summary><strong>Previous release highlights</strong></summary>

<br />

**v3.0.0 — Adaptive Evolution**

- Optional persistent preferences, feedback-linked experiences, evidence-gated strategy recommendations, and review-only improvement proposals.
- Preserves all 18 prompting techniques and v2.2 gates in the modern workflow.

**v2.2.0 — Specialist Coverage**

- Separates capability coverage from implementation depth, and enforces one selection profile.
- Independent architecture and codebase-design searches, skill-body evidence for exclusions, provisional selection when inspection is unavailable, and risk-based security coverage.
- Technical specificity, requirement traceability, pre-design activation, and an optional dependency-free ledger checker.

**v2.1.0 — Coverage-first Selection**

- Replaces global skill-count minimization with coverage-first selection and evidence-based redundancy checks.
- Introduces a software engineering playbook with 22 dimensions and a proportional design gate for new software.
- Progressive skill activation, independent review, and coverage auditing; immediate execution does not require an extra approval wait.
- Adds regression scenarios for FastAPI and other stacks and validates GitHub installation commands.

</details>

## Repository Layout

```text
skill-prompt-architect/
├── README.md
├── assets/readme/                 # Theme-aware README graphics
├── skills/
│   └── skill-prompt-architect/
│       ├── SKILL.md                 # Mode dispatcher and shared memory
│       ├── full-workflow.md         # Full engine
│       ├── profiles/
│       │   ├── light-compatibility.md
│       │   └── light-v2.1/          # Original Light engine
│       │       ├── workflow.md
│       │       ├── assets/
│       │       └── references/
│       ├── evolution/              # Preferences, feedback, memory, strategies
│       ├── scripts/
│       │   ├── audit_plan.py
│       │   └── evolution.py
│       ├── assets/                 # Modern master-prompt template
│       └── references/             # Modern prompting and engineering guidance
└── tests/                          # Validators, unit tests, regression scenarios
```

<details>
<summary><strong>Key files and references</strong></summary>

<br />

| File | Purpose |
| --- | --- |
| [SKILL.md](skills/skill-prompt-architect/SKILL.md) | Entry point and mode routing |
| [Light workflow](skills/skill-prompt-architect/profiles/light-v2.1/workflow.md) | Archived v2.1 instruction baseline |
| [Full workflow](skills/skill-prompt-architect/full-workflow.md) | Modern strict-coverage workflow |
| [Master prompt template](skills/skill-prompt-architect/assets/master-prompt.md) | Modern output structure |
| [Skill discovery](skills/skill-prompt-architect/references/skill-discovery.md) | Inventory and selection rules |
| [Audit ledger](skills/skill-prompt-architect/references/audit-ledger.md) | Optional selection and activation checker |
| [Evolution](skills/skill-prompt-architect/evolution/) | Learning, feedback, preferences, strategies, and memory management |
| [Regression scenarios](tests/scenarios.md) | Manual agent behavior checks |
| [Mode regression](tests/mode-regression.md) | Light and Full comparison criteria |

</details>

## Validation

```bash
git clone https://github.com/DestroyerDarkNess/skill-prompt-architect.git
cd skill-prompt-architect
python tests/validate.py
python -m unittest discover -s tests -p "test_*.py"
```

<details>
<summary>Windows commands</summary>

```powershell
py -3 tests/validate.py
py -3 -m unittest discover -s tests -p "test_*.py"
```

</details>

The structural validator checks frontmatter, reference links, technique entries, engineering dimensions, coverage and activation directives, archived baseline hashes, independent routing, and installation commands. Unit tests cover synthetic selection ledgers and temporary SQLite databases, including preference scopes, feedback, strategy promotion, privacy boundaries, and proposal lifecycle. No third-party Python dependencies are needed.

For behavioral evaluation, use [the regression scenarios](tests/scenarios.md) and [the Light vs. Full comparison](tests/mode-regression.md) with the same model, inventory, input, and execution environment. Automated tests validate declared metadata and structural behavior, not semantic truth, downstream code quality, or LLM compliance.

## Frequently Asked Questions

**Does Light use fewer skills by definition?**  
No. Light selects specialists by material contribution, compatibility, and coverage. It does not impose an arbitrary skill-count limit. The original v2.1 reference prompt selected ten skills, not just one.

**Will Light generate exactly the same code as v2.1?**  
Not necessarily. Its original instruction baseline is restored, with a small compatibility guard and optional memory integration. Actual output depends on the model, task, installed inventory, context, and execution. Generation is not mathematically deterministic.

**Does Full always require a complex architecture?**  
No. Coverage and design depth are separate. Full assesses applicable specialists independently; architecture must still be proportional to the task.

**Does it work without other installed skills?**  
Yes. It still produces a useful prompt with explicit gaps and fallbacks, without inventing skill names or installing additional skills.

**Does it train a model or execute all 18 prompting techniques?**  
No. It applies techniques as prompt-construction rules and specifies their requirements when appropriate. APE, Self-Consistency, Active-Prompt, ToT, and RAG require additional components for full execution; mentioning them does not claim those components ran.

## References

Based on concepts from the following resources:

- [DAIR.AI Prompt Engineering Guide](https://www.promptingguide.ai/)
- [Agent Skills Specification](https://agentskills.io/specification)
- [Vercel Skills CLI](https://github.com/vercel-labs/skills)

See the [source coverage map](skills/skill-prompt-architect/references/sources.md). This project is not a mirror of the complete Prompt Engineering Guide and does not include its datasets, papers, or notebooks.

---

<div align="center">

**Better prompts. Better-selected skills. Better-defined work.**

[View Repository](https://github.com/DestroyerDarkNess/skill-prompt-architect) · [Report an Issue](https://github.com/DestroyerDarkNess/skill-prompt-architect/issues) · [Give a Star](https://github.com/DestroyerDarkNess/skill-prompt-architect/stargazers)

</div>
