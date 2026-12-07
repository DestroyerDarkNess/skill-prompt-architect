<div align="center">

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="assets/readme/hero-dark.svg" />
    <img src="assets/readme/hero-light.svg" alt="Skill Prompt Architect — Turn ideas into precise, skill-aware prompts. 18 prompting techniques, 22 engineering dimensions, 2 independent workflows, 3 selection profiles. Optional Auto routing." width="100%" />
  </picture>
</p>

[![Version](https://img.shields.io/badge/version-5.2.2-18181b?style=flat)](#release-highlights)
[![Agent Skills](https://img.shields.io/badge/Agent%20Skills-compatible-0969da?style=flat)](https://agentskills.io/specification)
[![Stars](https://img.shields.io/github/stars/DestroyerDarkNess/skill-prompt-architect?style=flat&logo=github)](https://github.com/DestroyerDarkNess/skill-prompt-architect/stargazers)
[![Issues](https://img.shields.io/github/issues/DestroyerDarkNess/skill-prompt-architect?style=flat)](https://github.com/DestroyerDarkNess/skill-prompt-architect/issues)

[Getting Started](#getting-started) · [Light & Full](#two-modes-one-skill) · [Usage](#usage) · [Adaptive Memory](#adaptive-memory) · [Benchmark](#outcome-benchmark) · [Behavioral Evaluation](#behavioral-evaluation) · [Consistency](#semantic-consistency) · [Technical Knowledge](#technical-knowledge-memory) · [Skill Intelligence](#skill-intelligence) · [Context Budget](#context-budget) · [Skill Gaps](#skill-gap-discovery) · [Auto Routing](#smart-routing) · [Optimization](#prompt-optimization) · [Research](#research-engine) · [Requirements](#requirements-intelligence) · [Strategy](#strategic-decision--feasibility) · [Critic](#adversarial-critic) · [Planning](#planning--dependency) · [Orchestration](#intelligent-orchestration) · [Validation](#validation)

</div>

---

Skill Prompt Architect is an [Agent Skills](https://agentskills.io/specification)-compatible prompt architect that transforms rough ideas into structured, copy-paste-ready instructions for AI agents. It discovers the skills actually available in your environment, selects relevant specialists, resolves overlapping instructions, and builds a prompt tailored to your task.

Instead of asking your agent to follow every possible best practice, give it a coherent engineering strategy, clear requirements, and a verifiable definition of done. The core is harness-, model-, provider- and domain-agnostic; no host-specific adapter is required.

## Two Modes, One Skill

Choose the engineering approach that fits your task, or explicitly request [Auto routing](#smart-routing). Both modes preserve quality, correctness, modularity, testing, security, and verification. They differ in how they select specialists and specify the work.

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

These are optional installation examples, not runtime defaults or an exhaustive compatibility list. For a different or newly released host, use its documented native installation/loading mechanism. The skill does not invoke these commands automatically.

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
- Python 3.9+ (standard library only) for optional adaptive memory, benchmarking, semantic ledger checks and technical knowledge memory.

Compatible with Windows, Linux, and macOS. No additional repository dependencies or dedicated API keys are required to use the skill itself.

## Usage

Ask your agent to use `skill-prompt-architect` and describe your task. Unqualified generation now uses adaptive orchestration to choose relevant modules while preserving the existing engine preference or Full default. Direct Light, Full and Auto requests retain their existing workflows unless you explicitly request orchestration. You do not need to install a second skill.

```text
Use skill-prompt-architect to design a prompt for my project.
Research material unknowns, compare solutions when necessary, and preserve my scope.
```

To use a specific engine with adaptive orchestration, say `Use skill-prompt-architect in Light mode with orchestration.`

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
    B -. Material unknowns .-> R[Optional research and evidence]
    R -. Findings before design .-> L
    R -. Findings before design .-> F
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
| Requirements intelligence | Optional source-grounded scope analysis, ambiguity resolution and acceptance traceability. |
| Research and evidence | Optional pre-design investigation, source provenance, contradictory evidence, and scoped decision records. |
| Prompt engineering | 18 techniques from the DAIR.AI guide, selected by task and model capabilities. |
| Skill discovery | Global and local inventory, availability checks, duplicate-name resolution, and relevance-based selection. |
| Context engineering | Retrieval, tools, agents, workflows, handoffs, and relevant context selection. |
| Engineering coverage | 22 capability dimensions, including language, ecosystem, framework, architecture, modularity, quality, security, testing, and review. |
| Model adaptation | Reasoning models, small local models, tool-using agents, and multimodal models. |
| Quality gates | Rubric-based evaluation, planning and execution gates, risk-based security, uncertainty reporting, and acceptance criteria. |
| Dependency planning | Optional requirements-linked DAG, resource-aware waves, milestones and progress replay. |
| Task workflows | Generation, review, audit, orchestration, and template workflows, with references loaded on demand. |

See [prompting techniques](skills/skill-prompt-architect/references/techniques.md), [software engineering](skills/skill-prompt-architect/references/software-engineering.md), and [evaluation](skills/skill-prompt-architect/references/evaluation.md) for the modern workflow's detailed guidance.

## Intelligent Orchestration

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="assets/readme/orchestration-dark.svg" />
    <img src="assets/readme/orchestration-light.svg" alt="Intelligent orchestration: select relevant stages, preserve the original engine, audit the final handoff." width="100%" />
  </picture>
</p>

One request, a proportional workflow. Since v5.1 the entry point links to [operation-specific dispatch cards](skills/skill-prompt-architect/dispatch/) instead of loading every optional operation into the initial instructions. The host identifies material task signals, and the orchestration planner selects relevant stages and their prerequisites. Small self-contained tasks can stay with the original engine and a final audit; a complex integration may need research, requirements, strategy, critique and dependency planning.

| Request | Behavior |
| --- | --- |
| Ordinary prompt generation | Adaptive orchestration, existing mode preference or Full default |
| Direct Light, Full or Auto | Existing v4.5 workflow; explicitly requested modules only (normal factual research still applies) |
| Light, Full or Auto with orchestration | Adaptive stages around the resolved original engine |
| Standalone research, benchmarking, memory or planning | Existing independent operation; no unrelated prompt |

The final auditor re-runs the selected module validators against a shared requirements baseline and the actual final prompt. Missing ledgers, incompatible upstream evidence, unresolved material issues, stale fingerprints, and unverified target-token counts block the corresponding readiness claim. The host must still assess meaning, actual evidence, permissions and the original engine's own audit. It does not invoke models, browse, execute tasks, install skills or enable memory by itself. Benchmarks and optimization remain explicit, separately authorized experiments.

<details>
<summary><strong>Orchestration CLI and contract</strong></summary>

```bash
python scripts/orchestration.py plan request.json
python scripts/orchestration.py audit delivery.json
```

See the [workflow](skills/skill-prompt-architect/orchestration/workflow.md) and [ledger contract](skills/skill-prompt-architect/orchestration/ledger.md). Both commands accept stdin (`-`), use only the Python standard library, and return structured JSON. Keep ledgers private and save only with permission. An attestation is not independent proof of semantic truth or downstream quality.

</details>

## Research Engine

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="assets/readme/research-dark.svg" />
    <img src="assets/readme/research-light.svg" alt="Research Engine: frame material questions, inspect and cross-check sources, register evidence and alternative decisions before design. Light and Full remain independent." width="100%" />
  </picture>
</p>

Investigate the problem before designing the solution. The research workflow supports technical, scientific, repository, market, environment, and general investigations using the host's authorized research tools. It prioritizes material questions, records versioned evidence, checks freshness and declared independent origins, and exposes conflicting or missing evidence instead of inventing certainty.

The task-scoped **Evidence & Decision Registry** links claims to source anchors and connects decision alternatives to requirements, risks, and validation. The Python CLI checks declared metadata and links; the host performs the actual investigation and semantic assessment. It does not fetch URLs, execute retrieved code, or verify source authenticity by itself.

> Use skill-prompt-architect in Light mode. Research the current official documentation, available alternatives, and technical constraints before designing the prompt. Register material evidence and disclose unresolved questions. Preserve the original scope and engineering workflow.

For research alone, request a findings report without prompt generation. The module can also be used when the selected workflow needs material external facts and research is authorized. Ordinary self-contained tasks do not load it.

```bash
python scripts/research.py plan plan.json
python scripts/research.py audit ledger.json
```

See the [research workflow](skills/skill-prompt-architect/research/workflow.md) and [ledger contract](skills/skill-prompt-architect/research/ledger.md). The registry is stateless by default; save sanitized project records only with explicit authorization. Technical Knowledge Memory remains a separate opt-in store for reusable confirmed lessons.

## Requirements Intelligence

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="assets/readme/requirements-dark.svg" />
    <img src="assets/readme/requirements-light.svg" alt="Requirements Intelligence: classify user intent, resolve ambiguities, and trace accepted requirements to final prompt instructions and acceptance criteria." width="100%" />
  </picture>
</p>

Understand the problem before designing the solution. The optional analyst distinguishes explicit requirements, necessary derived requirements, deferred features and exclusions. It anchors classifications to declared user-source excerpts, records ambiguity alternatives and conflicts, and checks the final prompt against a fingerprinted baseline.

> Use skill-prompt-architect in Light mode with Requirements Intelligence. Analyze my request, distinguish necessary requirements from optional features, resolve reversible ambiguities, preserve exclusions, and trace every accepted requirement to the final prompt and its acceptance criteria.

Use requirements analysis alone to receive a brief without generating a prompt. Combine it with Research Engine to investigate factual unknowns without treating findings as permission to expand scope. Critical unresolved issues block a definitive handoff; reversible assumptions must be disclosed. Ordinary generation and the original Light and Full workflows remain unchanged.

```bash
python scripts/requirements.py baseline baseline.json
python scripts/requirements.py handoff handoff.json
```

See the [requirements workflow](skills/skill-prompt-architect/requirements/workflow.md) and [ledger contract](skills/skill-prompt-architect/requirements/ledger.md). The CLI checks declared source spans, derivation, dispositions, hashes and exact prompt fragments; the agent must still verify intent, necessity, semantic completeness and actual authorization. It does not store prompts or briefs. Keep input ledgers private and save only with explicit permission.

## Strategic Decision & Feasibility

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="assets/readme/strategy-dark.svg" />
    <img src="assets/readme/strategy-light.svg" alt="Strategic Decision and Feasibility: compare alternatives, check binding constraints and residual risk, and select an evidence-backed approach." width="100%" />
  </picture>
</p>

Choose a solution before designing it. The optional strategist compares meaningful alternatives against the frozen requirements baseline and current research evidence. The feasibility engine reviews technical, economic, resource, integration, operational, security and legal constraints; records residual risks and their controls; and blocks unsupported hard requirements instead of compensating for them with performance or cost scores.

| Evaluate | Compare | Decide |
| --- | --- | --- |
| Mandatory constraints, feasibility and risk | Pareto frontier on comparable preference measurements | Evidence-backed selection or explicit trade-off; preserve uncertainty |

> Use skill-prompt-architect in Light mode with Strategic Decision and Feasibility. Research the relevant alternatives, respect my budget and requirements, assess real compatibility and residual risks, and justify the selected approach before generating the master prompt.

```bash
python scripts/strategy.py feasibility ledger.json
python scripts/strategy.py compare ledger.json
```

See the [strategy workflow](skills/skill-prompt-architect/strategy/workflow.md) and [ledger contract](skills/skill-prompt-architect/strategy/ledger.md). The CLI re-audits requirements and research, checks declared evidence-linked measurements, and reports non-dominated options without arbitrary weighted scores. Unknown competitors, unresolved high/critical residual risks and conflicting decisions require review. Multiple non-dominated options require a supported trade-off decision or explicit authorization. The host verifies semantics, facts, applicability, consent and legal claims; the CLI cannot prove those independently. No automatic persistence or model calls. Ordinary generation remains unchanged.

## Adversarial Critic

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="assets/readme/critic-dark.svg" />
    <img src="assets/readme/critic-light.svg" alt="Adversarial Critic: challenge the proposal, respond to evidence, and re-review before delivery." width="100%" />
  </picture>
</p>

Challenge a solution before committing to it. The optional critic evaluates the problem, scope, alternatives, feasibility, architecture, failure modes, security and verification. It records concrete objections rather than rewarding the number of findings.

> Use skill-prompt-architect in Light mode with the Adversarial Critic Engine. Challenge the proposed solution, compare defensible alternatives, identify material failure modes, and correct supported defects without expanding scope. Use at most two review rounds.

```bash
python scripts/critic.py audit ledger.json
```

See the [critic workflow](skills/skill-prompt-architect/critic/workflow.md) and [ledger contract](skills/skill-prompt-architect/critic/ledger.md). The CLI re-audits the frozen requirements and optional research/strategy inputs, validates exact proposal spans and review-chain fingerprints, requires every prior objection to be reassessed, and blocks unresolved binding or material findings. The host performs the critical analysis and verifies semantic truth, consent, and evidence relevance. A separate pass is not necessarily an independent reviewer. No automatic task execution, LLM invocation, persistence, or modifications to Light and Full. Ordinary generation remains unchanged.

## Planning & Dependency

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="assets/readme/planning-dark.svg" />
    <img src="assets/readme/planning-light.svg" alt="Planning and Dependency: map prerequisites, schedule independent work, and track evidence-backed completion." width="100%" />
  </picture>
</p>

Turn a reviewed design into a proportional execution plan. The optional planner maps work and verification to active requirements, builds a dependency graph, identifies independent work, checks declared resource conflicts, and calculates a precedence-only critical path when estimates are available. Unknown durations stay unknown. Approval gates are included only when required; progress replay never authorizes execution.

> Use skill-prompt-architect in Light mode with Planning & Dependency. Build a proportional dependency graph, identify independent tasks, integration milestones, acceptance checks and recovery conditions. Preserve the original scope and engineering workflow.

```bash
python scripts/planning.py plan plan.json
python scripts/planning.py progress progress.json
```

See the [planning workflow](skills/skill-prompt-architect/planning/workflow.md) and [ledger contract](skills/skill-prompt-architect/planning/ledger.md). The CLI re-audits the requirements baseline and optional final prompt/critic, validates dependencies and acceptance coverage, and replays declared progress events. It cannot infer hidden dependencies, prove estimates, verify real execution or consent, or guarantee a resource-constrained schedule. No automatic execution, retry, rollback, persistence or engine changes. Ordinary generation remains unchanged.

## Behavioral Evaluation

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="assets/readme/behavior-dark.svg" />
    <img src="assets/readme/behavior-light.svg" alt="Behavioral evaluation: freeze controls, run matched trials, audit actual outcomes." width="100%" />
  </picture>
</p>

Compare skill releases with the same host, model, task, inventory, mode and independent acceptance harness. The evaluation protocol is harness-agnostic: new hosts do not need a new adapter. Freeze the release trees and controls, create fresh trial workspaces, alternate baseline/candidate order, capture all attempts, and audit the results with the existing Benchmark Engine. Missing trials block a clean success verdict. Optional observed metrics and traces remain separate from correctness; unknown token usage is not estimated from prompt size.

<table>
<tr>
<td width="33%" valign="top"><strong>Native</strong><br/>Use the host's available tools and independent sessions. No adapter.</td>
<td width="33%" valign="top"><strong>External</strong><br/>Import exact artifacts from any capable host. No adapter.</td>
<td width="33%" valign="top"><strong>Adapter</strong><br/>Optional automation using a trusted integration.</td>
</tr>
</table>

```bash
python scripts/behavior.py plan manifest.json --output approved-plan.json
python scripts/behavior.py prepare manifest.json --plan approved-plan.json --output-dir new-run
# Run the ticket using the host's actual capabilities, then save the receipt.
python scripts/behavior.py collect manifest.json --directory new-run --receipt receipt.json --execute-trusted-checks
python scripts/behavior.py audit new-run
```

Use `behavior.py capabilities observations.json` to validate capability observations, rather than guessing capabilities from a host name. External collection adds `--artifacts-dir /private/clean-export`. Repeat prepare/collect for each scheduled attempt. Existing schema 1 adapter manifests and `run` still work; the [OpenCode example](skills/skill-prompt-architect/behavior/adapters/opencode.py) is optional, not a dependency. Review and authorize the experiment before execution. Fresh workspaces are not security sandboxes; host configuration and permissions must be isolated by the operator. Portable receipts are attestations, not proof of model identity or isolation. Offline tests do not run a live LLM.

Read the [Universal Host Protocol](skills/skill-prompt-architect/behavior/host-protocol.md), [workflow](skills/skill-prompt-architect/behavior/workflow.md), [manifest and CLI contract](skills/skill-prompt-architect/behavior/cli.md), and [host evaluation scenarios](tests/host-evaluation.md).

## Outcome Benchmark

Evaluate the actual results of your prompts, not just their wording. The optional benchmark engine compares independently generated deliverables using the same task, model, skill inventory, context, settings and frozen acceptance harness.

| Capture | Compare | Learn |
| --- | --- | --- |
| Hash prompts, deliverables and controls; record real check results. | Compare matched trials, report regressions and incomplete evidence. | Review human preferences and measured outcomes separately; optionally record verified feedback with consent. |

> Use skill-prompt-architect to benchmark my completed Light and Full projects. Define a common independent acceptance suite, compare equivalent runs, and report actual regressions, scope fit and maintainability. Ask for authorization before executing the checks.

The benchmark is **opt-in** and does not alter either generation workflow. It does not generate or execute LLM sessions automatically. It runs only explicitly authorized local commands; use a trusted acceptance harness and an appropriate sandbox for generated code. No extra dependencies or paid API are required by the runner.

```bash
python scripts/benchmark.py --help
```

Read the [benchmark workflow](skills/skill-prompt-architect/benchmark/workflow.md), [CLI contract and examples](skills/skill-prompt-architect/benchmark/cli.md), and [evaluation rubric](skills/skill-prompt-architect/benchmark/rubric.md). Reports are private JSON, contain hashes instead of raw code and prompts, and distinguish pass, fail, timeout, unavailable and not-run. A missing check is not a pass. Human ratings and reported tokens/cost are not used to override mandatory failures. Matching declared controls do not prove experimental provenance; no automatic winner score or strategy promotion is performed.

## Semantic Consistency

Review the meaning of a prompt, not just its structure. This optional layer combines a source-grounded agent review with a deterministic checker of declared constraints.

| Review area | What it catches |
| --- | --- |
| Requirements and acceptance | Missing coverage, contradictory thresholds and weaker acceptance criteria |
| Tooling and skills | Conflicting active choices, such as two incompatible primary formatters |
| Scope | Untraced active directives and unsolicited features |
| Technical facts | Declared deprecated, unverified or expired claims |
| Semantics, feasibility and security | Agent-reviewed meaning, provider behavior, limitations and risk |

> Use skill-prompt-architect in Light mode to generate a prompt for my project. Then audit its semantic consistency against my original requirements. Fix only supported defects, without expanding the scope.

```bash
python scripts/consistency.py ledger.json
```

Run from the installed skill directory. The CLI checks a structured ledger supplied by the reviewing agent; it does not interpret natural language or independently verify facts. Exit codes distinguish declared pass, failure, invalid input and unresolved review. No extra checks are imposed on ordinary Light or Full generations. See the [review workflow](skills/skill-prompt-architect/consistency/workflow.md) and [ledger contract](skills/skill-prompt-architect/consistency/ledger.md).

## Technical Knowledge Memory

Reuse evidence-backed technical lessons without turning them into rigid rules. This store is separate from adaptive strategy memory and starts disabled. Enable it explicitly to make relevant, confirmed and unexpired lessons available during generation in either mode.

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="assets/readme/knowledge-dark.svg" />
    <img src="assets/readme/knowledge-light.svg" alt="Technical knowledge lifecycle: candidate, confirmed with evidence, stale or revoked. Only confirmed unexpired relevant lessons are retrieved." width="100%" />
  </picture>
</p>

> Enable technical knowledge memory. When we discover a concrete technical error, propose a scoped lesson with evidence and an expiration date. Ask before saving or confirming it.

```bash
python scripts/knowledge.py status
python scripts/knowledge.py enable
python scripts/knowledge.py add lesson.json
python scripts/knowledge.py confirm LESSON_ID evidence.json --confirm
python scripts/knowledge.py context --domain software --stack python fastapi
```

A confirmed lesson is an authorized attestation, not independent verification by the CLI. Revalidate material claims before use. Scope lessons by domain, stack and optionally a user-approved project alias. Expired or revoked lessons never enter normal context retrieval. No automatic promotion from benchmark results, no raw prompts or source code, and no network calls by the CLI.

Local database: `~/.agents/memory/skill-prompt-architect/knowledge.sqlite3`. It is not encrypted by the package. Use `disable`, `export`, `revoke`, `forget`, `forget-project` and `reset --confirm` to manage it independently. To disable all memory, disable this store, adaptive memory, and the intelligence cache. See the [learning workflow](skills/skill-prompt-architect/knowledge/workflow.md) and [CLI examples](skills/skill-prompt-architect/knowledge/cli.md).

## Skill Intelligence

Inspect installed skill revisions and build a local, evidence-anchored map of their capabilities and relationships. Reuse relevant assessments without overriding Light or Full selection rules.

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="assets/readme/intelligence-dark.svg" />
    <img src="assets/readme/intelligence-light.svg" alt="Skill intelligence: discover revisions, anchor evidence, reuse scoped advisory relationships. Changes invalidate old assessments." width="100%" />
  </picture>
</p>

| Relationship | Meaning |
| --- | --- |
| Overlap | Shared material responsibilities |
| Conflict | Incompatible applicable guidance |
| Complementary | Distinct compatible contributions |
| Equivalent | Equivalent contribution for one tag and context, not automatic whole-skill equivalence |
| Depends on | Directional, assessed dependency |

> Use skill-prompt-architect to inspect my installed skills and identify material conflicts and complementary capabilities. Ask before persisting assessments, and preserve my selected Light or Full workflow.

```bash
python scripts/intelligence.py --help
python scripts/intelligence.py status
python scripts/intelligence.py scan --root 'global=/path/to/skills'
python scripts/intelligence.py enable
python scripts/intelligence.py sync --inventory my-agent --root 'global=/path/to/skills'
python scripts/intelligence.py graph --inventory my-agent --root 'global=/path/to/skills' --domain software --stack python fastapi
```

Replace the example root with the actual installed directory and include all authorized roots for that inventory. The graph is opt-in and uses a separate `intelligence.sqlite3` database. File hashes detect entry-file changes, and affected assessments are retired on sync. Agent-reviewed evidence anchors verify exact source lines, not their meaning. Native host discovery and current instruction inspection remain authoritative; auxiliary files require separate reinspection. No automatic rankings, exclusions, installs, source modifications or network calls. See the [workflow](skills/skill-prompt-architect/intelligence/workflow.md) and [CLI contract](skills/skill-prompt-architect/intelligence/cli.md).

## Context Budget

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="assets/readme/budget-dark.svg" />
    <img src="assets/readme/budget-light.svg" alt="Context Budget" width="100%" />
  </picture>
</p>

Adapt prompts to a target model context budget without changing engineering mode. Preserve protected requirements, architecture, acceptance criteria and dependency closure; prioritize optional context and report overflow instead of truncation.

> Generate a Light prompt, then audit it against an 8,192-token window. Preserve all requirements and label estimates.

```bash
python scripts/context_budget.py --help
```

[Workflow](skills/skill-prompt-architect/context-budget/workflow.md) · [Ledger format](skills/skill-prompt-architect/context-budget/ledger.md)

The planner uses declared token counts, not a tokenizer. Recount the assembled prompt with actual host overhead before claiming fit.

## Skill Gap Discovery

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="assets/readme/gaps-dark.svg" />
    <img src="assets/readme/gaps-light.svg" alt="Skill Gap Discovery" width="100%" />
  </picture>
</p>

Identify missing expertise in the installed inventory, search public sources with permission, inspect pinned source instructions and auxiliary files, and rank reviewed candidates by required coverage.

> Find missing specialists for this task, inspect public candidate sources and recommend suitable options. Do not install anything.

```bash
python scripts/skill_gaps.py --help
```

[Workflow](skills/skill-prompt-architect/skill-gaps/workflow.md) · [Ledger format](skills/skill-prompt-architect/skill-gaps/ledger.md)

The host performs authorized discovery. The script validates declared evidence, not source truth or security. No automatic installation, activation or persistence. Keep fallbacks until actual native discovery confirms availability.

## Smart Routing

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="assets/readme/routing-dark.svg" />
    <img src="assets/readme/routing-light.svg" alt="Auto routes an explicit request to either Light or Full, using matched outcomes, confirmed preferences and task signals. The two engines remain independent." width="100%" />
  </picture>
</p>

Auto is an optional dispatcher, not a third generation engine. It uses declared task signals, confirmed scoped preferences and, when available, repeated controlled benchmark evidence for the exact task. A direct Light or Full request always takes priority. Full is still the default when no mode or saved preference is supplied.

> Use skill-prompt-architect in Auto mode. Choose the most suitable engine for my task, using my confirmed preferences and relevant evidence. Explain the choice without changing the original workflows.

```bash
python scripts/routing.py --help
```

See the [routing workflow](skills/skill-prompt-architect/routing/workflow.md). Auto does not train a classifier, save new preferences, infer availability, or replace the selected engine's coverage gates. Context size is not a routing criterion.

## Prompt Optimization

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="assets/readme/optimization-dark.svg" />
    <img src="assets/readme/optimization-light.svg" alt="Freeze baseline and candidates, select a unique winner on matched development trials, confirm on independent holdout trials, then request user review. Otherwise retain the baseline." width="100%" />
  </picture>
</p>

Optimize prompts against observed downstream outcomes rather than length or subjective scores alone. The experimental workflow uses the selected original engine, bounded candidate generation by the host model, independent acceptance checks, frozen prompt hashes, matched development trials, and a separate holdout confirmation. A unique winner must pass required checks without regression and meet the declared objective on both splits. Ties, incomplete results or failed confirmation retain the original.

> Use skill-prompt-architect in Light mode and propose a controlled prompt optimization experiment. Preserve the original scope and architecture, agree on independent checks and a budget, and request authorization before executing candidate prompts. Keep the original unless a candidate is independently confirmed and I approve adoption.

```bash
python scripts/optimize.py --help
```

See the [optimization workflow](skills/skill-prompt-architect/optimization/workflow.md) and [CLI contract](skills/skill-prompt-architect/optimization/cli.md). The CLI freezes controls and evaluates benchmark reports; the host or user drafts and executes candidate prompts in isolated sessions. It has no bundled LLM client, sandbox, network calls, automatic adoption, or memory promotion. Resource metrics are operator-reported and hashes do not prove semantic independence.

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

**v5.2.2** — Host-neutral Discovery Hotfix.

- Remove the inherited default harness, hard-coded inventory commands and host-specific discovery roots from both active engineering workflows.
- Use one mandatory [host-neutral discovery policy](skills/skill-prompt-architect/references/host-discovery.md) for direct and orchestrated modes. Unknown targets remain unknown; native catalogs and verified read-only inventory mechanisms take precedence. No package downloads for local discovery.
- Preserve eight of ten Light archive files exactly; patch only the workflow's discovery paragraph and its discovery reference. Full receives the equivalent discovery-only change. Original archive hashes remain recorded, with a separate two-file patch manifest.
- Host-specific adapters and installation examples remain optional; no core dependency. Static regression checks do not establish behavior across all real hosts.

**v5.2.1** — Universal Host Compatibility.

- Introduce adapter-free native and external trial transport with portable tickets and receipts.
- Discover capabilities rather than assume a harness, model or provider; unknown capabilities remain unknown.
- Import clean external deliverables and run the same independent acceptance harness; preserve failure records, detect control drift and reject reused session aliases.
- Keep schema 1 adapter workflows compatible; no core host-specific dependency. Portable attestations are not proof of execution or isolation.

**v5.2.0** — Behavioral Evaluation & Regression Automation.

- Freeze controlled release comparisons, stage fresh workspaces and alternate paired trial order.
- Use the existing Benchmark Engine to execute independent acceptance checks; retain incomplete and failed attempts.
- Report measured adapter wall time, optional host-reported metrics and trace evidence with matched-pair coverage; never infer tokens from file sizes.
- Include an optional OpenCode CLI adapter and a generic host adapter contract. No live model results are claimed by the offline suite.

**v5.1.0** — Stability & Progressive Loading.

- Load operation-specific dispatch cards only when the task needs them; the original Light and Full engines are unchanged. The initial `SKILL.md` is 11,852 bytes versus 23,047 bytes in v5.0.0 (48.57% smaller); this is a file-size measurement, not observed model-token savings.
- Preserve the v5.0 optional dispatch instructions with a hash-checked baseline (relative Markdown links rebased).
- Harden adaptive-memory JSON input against duplicate keys, non-finite constants and oversized file reads; close test-owned SQLite connections explicitly.
- Add a repeatable isolated release check and full orchestration CLI smoke tests. See [behavioral evaluation protocol](tests/host-evaluation.md) for actual model evaluation; offline checks do not measure LLM quality.

**v5.0.0** — Intelligent Orchestration.

- Task-driven stage selection with explicit prerequisites, proportional effort and unchanged direct-engine behavior.
- Shared requirements and evidence fingerprints, existing validator integration, and a final audit bound to the actual delivered prompt.
- Automatic coordination is host-assisted; experimental execution, installation and persistent learning remain explicitly authorized.

**v4.5.0** — Planning & Dependency Engine.

- Requirements-linked DAG with integration, verification, approval and final milestone nodes.
- Conservative parallel waves, shared-resource conflict detection and estimated precedence-only critical paths.
- Frozen plan progress replay, bounded retries, approval spans, and blocked-dependency propagation. No automatic execution or changes to the original engines.

**v4.4.0** — Adversarial Critic Engine.

- Eight critical-review lenses, exact-span objections, evidence-aware dispositions and bounded review rounds.
- Frozen proposal and upstream fingerprints, mandatory reassessment of prior findings, and explicit unresolved blockers.
- Optional critique-only or generation-plus-review; no automatic changes to either original engine.

**v4.3.0** — Strategic Decision & Feasibility Engine.

- Re-audits frozen requirements and current research before comparing alternatives.
- Hard constraints, seven feasibility dimensions and evidence-linked residual risks cannot be offset by preference scores.
- Pareto comparison preserves trade-offs and uncertainty; no automatic source changes, persistence or changes to Light and Full.

**v4.2.0** — Requirements Intelligence Engine.

- Source-anchored requirements baseline, necessary derivation, optional feature authorization, and explicit exclusions.
- Blocking versus reversible ambiguities, conflict review, and frozen baseline-to-prompt traceability.
- Analysis-only or generation-plus-analysis, with unchanged Light and Full workflows and no automatic persistence.

**v4.1.0** — Research Engine & Evidence Registry.

- Pre-design research with a bounded question plan, source-specific evidence and explicit uncertainty.
- Source provenance, declared origin deduplication, observation freshness, contradictory evidence and decision traceability.
- Research-only or generation-plus-research workflows, with no automatic execution, persistence, or changes to Light and Full.

**v4.0.0** — Smart Routing & Experimental Prompt Optimization.

- Explicit Auto routing resolves one existing workflow, using scoped preferences, task signals and optional matched outcome evidence.
- Frozen same-engine candidates, paired development selection and independent holdout confirmation, with baseline retention on ties or failed evidence.
- Both generation engines, legacy defaults, and all previous memory schemas remain unchanged. No automatic source edits or model calls.

**v3.7.0** — Context Budget & Skill Gap Discovery.

- Opt-in budget planning with protected dependency closure, explicit reserves and overflow reporting.
- Independent external discovery workflow with pinned GitHub candidate recommendations, evidence and risk checks.
- Both original generation engines and existing memory schemas remain unchanged.

**v3.6.0** — Skill Intelligence Engine.

- Adds scoped filesystem inventories, SHA-256 revisions, duplicate-name reporting, and opt-in SQLite snapshots.
- Records evidence-anchored capability profiles and five types of advisory relationships; changed or removed entry files invalidate affected assessments.
- Keeps the original Light and Full generation workflows, benchmark and other memory stores independent.

**v3.5.0** — Semantic Consistency & Technical Knowledge Memory.

- Optional source-grounded semantic review and deterministic constraint ledger.
- Evidence-linked, scoped technical lessons with explicit confirmation, expiration, revocation and privacy controls.
- Independent opt-in storage and no changes to the archived Light or existing Full generation files.

**v3.4.0** — Outcome Benchmark Engine.

- Adds opt-in capture and paired comparison of real downstream acceptance checks.
- Rejects incompatible controls, duplicate or unmatched trials, and distinguishes missing evidence from observed failures.
- Keeps human reviews and efficiency observations separate from functional gates.
- Preserves both generation workflows and existing adaptive memory without schema changes.

**v3.3.0** — Restored Light, independent Full.

The Light dispatcher uses the archived v2.1 engineering instruction body (with the v5.2.2 discovery-only patch), eight reference files (one discovery reference patched), and original master-prompt template in [`profiles/light-v2.1/`](skills/skill-prompt-architect/profiles/light-v2.1/). It does not load the previous strict-Light policy or Full gates. A [small compatibility guard](skills/skill-prompt-architect/profiles/light-compatibility.md) protects modularity, independent functional services, semantic correctness, and conflict resolution without creating a new minimization algorithm. Full remains the default for backward compatibility. Older v3.0 runs remain Full and the SQLite database stays compatible.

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
│       ├── dispatch/                # On-demand operation rules
│       ├── full-workflow.md         # Full engine
│       ├── profiles/
│       │   ├── light-compatibility.md
│       │   └── light-v2.1/          # Original Light engine
│       │       ├── workflow.md
│       │       ├── assets/
│       │       └── references/
│       ├── orchestration/          # Adaptive stages and final handoff
│       ├── requirements/           # Intent, scope and acceptance traceability
│       ├── strategy/               # Alternative comparison and feasibility
│       ├── critic/                 # Bounded adversarial review
│       ├── planning/               # Dependency graph and progress replay
│       ├── research/               # Pre-design research and evidence registry
│       ├── benchmark/              # Opt-in outcome evaluation
│       ├── behavior/               # Portable host trials and optional adapters
│       ├── consistency/            # Optional semantic review
│       ├── knowledge/              # Scoped technical lesson lifecycle
│       ├── intelligence/           # Advisory skill inventory and graph
│       ├── context-budget/         # Optional context planning
│       ├── skill-gaps/             # External specialist recommendations
│       ├── routing/                # Optional Auto dispatcher
│       ├── optimization/           # Controlled prompt experiments
│       ├── evolution/              # Preferences, feedback, memory, strategies
│       ├── scripts/
│       │   ├── audit_plan.py
│       │   ├── evolution.py
│       │   ├── benchmark.py
│       │   ├── behavior.py
│       │   ├── host_protocol.py
│       │   ├── consistency.py
│       │   ├── knowledge.py
│       │   ├── intelligence.py
│       │   ├── context_budget.py
│       │   ├── skill_gaps.py
│       │   ├── routing.py
│       │   ├── optimize.py
│       │   ├── research.py
│       │   ├── requirements.py
│       │   ├── strategy.py
│       │   ├── critic.py
│       │   ├── planning.py
│       │   └── orchestration.py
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
| [Light workflow](skills/skill-prompt-architect/profiles/light-v2.1/workflow.md) | v2.1 engineering baseline with discovery-only patch |
| [Full workflow](skills/skill-prompt-architect/full-workflow.md) | Modern strict-coverage workflow |
| [Master prompt template](skills/skill-prompt-architect/assets/master-prompt.md) | Modern output structure |
| [Skill discovery](skills/skill-prompt-architect/references/skill-discovery.md) | Inventory and selection rules |
| [Audit ledger](skills/skill-prompt-architect/references/audit-ledger.md) | Optional selection and activation checker |
| [Evolution](skills/skill-prompt-architect/evolution/) | Learning, feedback, preferences, strategies, and memory management |
| [Regression scenarios](tests/scenarios.md) | Manual agent behavior checks |
| [Mode regression](tests/mode-regression.md) | Light and Full comparison criteria |

</details>

## Validation

The release runner executes the structural check and each trusted local test module in a separate process, reports timeouts and failures without treating them as passes, and does not require an LLM or network access.

```bash
python tests/release_check.py
```

To evaluate actual generation, follow the [host evaluation protocol](tests/host-evaluation.md) or use the [behavioral evaluation runner](skills/skill-prompt-architect/behavior/cli.md). Record real model/host versions, installed inventory, controlled tasks, acceptance evidence and actual usage separately from file-size measurements. No model runs are claimed by the offline suite.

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

The structural validator checks frontmatter, reference links, technique entries, engineering dimensions, coverage and activation directives, archived baseline hashes, independent routing, and installation commands. Unit tests cover synthetic selection ledgers and temporary SQLite databases, including preference scopes, feedback, strategy promotion, privacy boundaries, and proposal lifecycle. The benchmark tests additionally execute a synthetic acceptance harness and check regression detection, matching controls, unavailable checks, timeouts, output privacy, and artifact integrity. The semantic ledger and knowledge tests cover contradictions, weak acceptance, uncertainty, consent, evidence metadata, expiration and scope isolation. Intelligence tests cover real temporary skill files, duplicate names, content changes, evidence digests, scope isolation and consent. Budget and gap tests cover protected overflow, dependency closure, ranking, pinning, evidence metadata and unsafe candidate identifiers. Research tests cover budgets, provenance, freshness, conflicts, decisions, malformed input and privacy boundaries. Critic tests cover review chains, exact spans, repeated objections, closure rules, upstream audits and round budgets. Orchestration tests exercise real cross-module validators with synthetic shared ledgers, including missing stages, stale handoffs and protected mode selection. No third-party Python dependencies are needed.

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
