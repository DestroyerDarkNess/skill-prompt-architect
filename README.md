<div align="center">

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="assets/readme/hero-dark.svg" />
    <img src="assets/readme/hero-light.svg" alt="Skill Prompt Architect — Design, improve and evolve software and prompts. 18 prompting techniques, 22 engineering dimensions, 2 independent workflows, 3 selection profiles. Default Auto routing and Hybrid lifecycle." width="100%" />
  </picture>
</p>

[![Version](https://img.shields.io/badge/version-5.5.4-18181b?style=flat)](#project-lifecycle)
[![Agent Skills](https://img.shields.io/badge/Agent%20Skills-compatible-0969da?style=flat)](https://agentskills.io/specification)
[![Stars](https://img.shields.io/github/stars/DestroyerDarkNess/skill-prompt-architect?style=flat&logo=github)](https://github.com/DestroyerDarkNess/skill-prompt-architect/stargazers)
[![Issues](https://img.shields.io/github/issues/DestroyerDarkNess/skill-prompt-architect?style=flat)](https://github.com/DestroyerDarkNess/skill-prompt-architect/issues)

[Getting Started](#getting-started) · [Lifecycle](#project-lifecycle) · [Engineering Modes](#two-modes-one-skill) · [Usage Examples](#usage--practical-examples) · [Automatic Prompt Hook](#automatic-prompt-hook) · [Adaptive Memory](#adaptive-memory) · [Benchmark](#outcome-benchmark) · [Behavioral Evaluation](#behavioral-evaluation) · [Consistency](#semantic-consistency) · [Technical Knowledge](#technical-knowledge-memory) · [Skill Intelligence](#skill-intelligence) · [Context Budget](#context-budget) · [Skill Gaps](#skill-gap-discovery) · [Auto Routing](#smart-routing) · [Optimization](#prompt-optimization) · [Research](#research-engine) · [Requirements](#requirements-intelligence) · [Strategy](#strategic-decision--feasibility) · [Critic](#adversarial-critic) · [Planning](#planning--dependency) · [Orchestration](#intelligent-orchestration) · [Validation](#validation)

</div>

---

Skill Prompt Architect is an [Agent Skills](https://agentskills.io/specification)-compatible prompt architect that transforms rough ideas into structured, copy-paste-ready instructions for AI agents. It discovers the skills actually available in your environment, selects relevant specialists, resolves overlapping instructions, and builds a prompt tailored to your task.

Instead of asking your agent to follow every possible best practice, give it a coherent engineering strategy, clear requirements, and a verifiable definition of done. The core is harness-, model-, provider- and domain-agnostic; no host-specific adapter is required.

## Automatic Prompt Hook

Use the architect manually, or install an optional hook once and write ordinary tasks. **Disabled by default.** Installing an Agent Skill alone does not register a pre-message hook. The core remains harness-, provider- and model-independent.

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="assets/readme/hooks-dark.svg" />
    <img src="assets/readme/hooks-light.svg" alt="Optional hook: manual passthrough, same-turn skill activation or strict separate compilation where supported." width="100%" />
  </picture>
</p>

### Install skill + hook in one step (Windows PowerShell)

**No clone, no manual download, no directory changes.** Close the agents you want to configure, then paste this single command into an interactive PowerShell terminal:

```powershell
& ([scriptblock]::Create((irm 'https://raw.githubusercontent.com/DestroyerDarkNess/skill-prompt-architect/main/install.ps1')))
```

The command downloads and executes the public [installer](install.ps1). Review the source first and run it only if you trust the repository. It requires Node.js/npm (`npx`) and internet access; Python 3.9+ is required only if you choose hooks. Publish this release to `main` before using the remote command.

**Two menus, one command:**

1. The native `npx skills@latest` installer lets you select the agents that receive the skill, using global scope. It retains its normal confirmation prompts; no automatic agent selection is forced.
2. The installer then offers an independent hook menu. Select one or several supported hosts, choose whether to enable their hooks, or select `0` to finish without changing hooks. Choose only hosts where you completed the skill installation.

```text
[2/2] Optional automatic prompt hooks
  1. OpenCode 1.x (CLI / Desktop)
  2. OpenCode 2.x (CLI / Desktop)
  3. Codex (CLI / Desktop)
  4. Claude Code
  5. Gemini CLI
  6. OpenCode (auto-detect CLI or reuse existing registration)
  0. Skip hooks / finish (existing hooks unchanged)
Choose one or several numbers, separated by commas: 1,3
Enable selected hooks? [Y/n] (0 to cancel): Y
```

The example selects the OpenCode 1.x and Codex hooks. Other Agent Skills-compatible hosts can use the skill manually even if they do not yet have an adapter. **Never install both OpenCode majors**; choose the actual major in Desktop without requiring the CLI. The installer refuses conflicting registrations instead of removing them. Existing owned registrations are reused; this is not a forced runtime refresh. If the native installation was cancelled, select `0` to avoid hook changes.

<details>
<summary><strong>Local ZIP, explicit hook selection and custom paths</strong></summary>

If you already downloaded the release, run `.\install.ps1` from its extracted root, or specify a host directly using `.\install.ps1 -Harness codex`. `-Harness opencode-v1,codex` selects multiple hooks, while `-Disabled` registers them disabled. The native Skills CLI menu is retained. `-Source` overrides the source; `-SkillRoot` overrides the installed global directory (`~/.agents/skills/skill-prompt-architect` by default). No execution-policy change or administrator permissions are requested.

</details>

Restart the selected hosts and approve hooks if required. The local self-test is **not** live host verification.

| Host | Installed activation | Strict separate compiler |
| --- | --- | --- |
| Codex | `UserPromptSubmit` | Not provided by this adapter |
| Claude Code | `UserPromptSubmit` | Not provided by this adapter |
| Gemini CLI | `BeforeAgent` | Not provided by this adapter |
| OpenCode 1.x | `chat.message` | Not provided by this adapter |
| OpenCode 2.x | session `prompt` | Not provided by this adapter |
| Custom harness | Host-owned protocol | Optional with a real compiler and context binding |

The packaged host adapters use **same-turn activation**, not a separate pre-LLM master prompt: they inject a static trusted instruction to load the actual architect, apply it internally and continue the original authorized task. The original text is not elevated to developer/system privilege. No additional model or API key is configured. OpenCode skips unsafe multipart/attachment transformations. Model compliance and native loading must be verified in the actual client.

### Manage a registered hook (no directory changes)

Use the identifier selected above. For an existing OpenCode registration, the `opencode` alias works without its CLI on PATH.

```powershell
$p = Join-Path $HOME '.agents\skills\skill-prompt-architect\scripts\install_hook.py'
python $p status --host codex
python $p doctor --host codex
python $p disable --host codex
python $p enable --host codex
python $p configure --host codex --engineering-mode Auto --lifecycle Hybrid --scope tasks
python $p uninstall --host codex
```

Each host has independent settings. Registration preserves unrelated JSON entries and backs up existing files; uninstall removes only the owned registration. `doctor` tests the local hook fixture, not actual host trust or model behavior. See the complete [installation and compatibility guide](skills/skill-prompt-architect/hooks/install.md) for Windows, custom locations, restart/trust requirements, limitations and the strict compiler bridge.

### Use it without mentioning the architect

```text
Fix the race condition in the worker. Keep the public API compatible and add a regression test.
```

```text
Inspect this repository, find incomplete functionality, and implement the highest-impact authorized improvements.
```

```text
Design and build a new inventory API with transactional stock reservations and tests.
```

### Strict pre-LLM compilation for capable hosts

The [host-neutral hook protocol](skills/skill-prompt-architect/hooks/protocol.md) supports `prepare` / `finish` and the Python `intercept` API. The optional [compiler bridge](skills/skill-prompt-architect/scripts/compiler_bridge.py) runs a **user-configured, trusted compile-only executable** and binds its receipt; the host revalidates its current context and delivers at user privilege. This separate path requires a real compiler, explicit model-call authorization and immutable context metadata; it is not automatically wired to the above commercial adapters. A compiler timeout or invalid receipt falls back to the original input. No built-in provider, credential or model client is introduced.

| Strict protocol setting | Default | Behavior |
| --- | --- | --- |
| `enabled` | `false` | Manual use. |
| `scope` | `tasks` | Task turns; `all-user-text` additionally includes conversation and follow-ups. |
| `transport` | `auto` | Prefer verified replacement, then verified user-context augmentation. |
| `engineering_mode` | `Auto` | Explicit user choices win. |
| `lifecycle` | `Hybrid` | Explicit user choices win. |

See the [strict workflow](skills/skill-prompt-architect/hooks/workflow.md) for context, authorization, recursion, failure and privacy boundaries.

## Project Lifecycle

**v5.5.4** — Optional Host Hook Installer, with Software Evolution & Maintenance Architecture. Two independent dimensions: **Hybrid** is the default lifecycle policy, **Auto** is the default engineering mode. Neither implies execution permission.

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="assets/readme/lifecycle-dark.svg" />
    <img src="assets/readme/lifecycle-light.svg" alt="Hybrid default lifecycle chooses Greenfield, Brownfield or Hybrid from project state. Auto independently selects Light or Full." width="100%" />
  </picture>
</p>

| Lifecycle | When to use | Responsibilities |
| --- | --- | --- |
| Greenfield | New independent project | Requirements, design, contracts, acceptance criteria. |
| Brownfield | Existing codebase, bugs, features, refactoring, scaling | Inspect actual implementation; reproduce defects; preserve compatibility, data and architecture; verify regressions. |
| Hybrid (default policy) | New projects, established projects, or new subsystems inside existing software | Resolve the effective branch from evidence; combine new design and existing-system safeguards only when needed. |

Hybrid is not an instruction to add complexity. A small bug fix resolves Brownfield; a new application resolves Greenfield; adding a new subsystem to an established product resolves Hybrid. Unknown state requires inspection before changes. Non-project requests skip lifecycle-specific work.

| Request | Lifecycle policy → effective branch | Engineering mode |
| --- | --- | --- |
| Fix a bug in this service | Hybrid → Brownfield | Auto, often Light for a focused edit |
| Design a new standalone API | Hybrid → Greenfield | Auto, based on task risk and complexity |
| Add a new billing subsystem | Hybrid → Hybrid | Auto, often Full for a high-impact integration |
| Audit an inaccessible repository | Hybrid → Unresolved | Auto, conservative under uncertainty |
| Explicit Brownfield + Light | Brownfield → Brownfield if compatible | Light |

The shared [lifecycle workflow](skills/skill-prompt-architect/lifecycle/workflow.md) applies to both direct and orchestrated generation. The [lifecycle ledger](skills/skill-prompt-architect/lifecycle/ledger.md) validates the scope, final prompt fragments and declared review; it does not inspect repositories or run tests itself. The original Light and Full engineering workflows remain independent.

```bash
python scripts/lifecycle.py plan request.json
python scripts/lifecycle.py audit delivery.json
```

## Two Modes, One Skill

By default, [Auto routing](#smart-routing) chooses one engineering engine based on grounded task signals, confirmed preferences and applicable benchmark evidence. Override it with Light or Full. Both modes preserve quality, correctness, modularity, testing, security, and verification. They differ in how they select specialists and specify the work.

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="assets/readme/modes-dark.svg" />
    <img src="assets/readme/modes-light.svg" alt="Light: original v2.1 pragmatic engineering. Full: modern v3.x comprehensive engineering. Both cover quality, testing and verification." width="100%" />
  </picture>
</p>

<p align="center">
  <a href="skills/skill-prompt-architect/profiles/light-v2.1/workflow.md"><strong>Explore the Light workflow</strong></a> &nbsp;·&nbsp;
  <a href="skills/skill-prompt-architect/full-workflow.md"><strong>Explore the Full workflow</strong></a>
</p>

> [!IMPORTANT]
> Auto is the default routing policy, not a third engine. Light is not a reduced-quality or minimalist mode. It restores the actual v2.1 workflow, references, and master-prompt template. Full retains the modern strict-coverage workflow. Neither mode has a fixed skill-count limit, and both support optional adaptive memory.

### At a glance

| | Light | Full |
| --- | --- | --- |
| Selection | Pragmatic, coverage-first | Strict, independently audited |
| Specialist overlap | Prioritize material contributions | Require evidence of full equivalence for exclusions |
| Architecture | Proportional, implementation decisions delegated | Explicit architecture and codebase-design analysis |
| Prompt detail | Task-specific, with room for implementation choices | Detailed contracts and engineering guidance |
| Quality, testing, security | Required where applicable | Required where applicable |
| Adaptive memory | Supported | Supported |
| Default selection | Chosen by Auto when appropriate | Chosen by Auto when appropriate |

## Getting Started

**Want automatic activation?** Use the [one-command skill + hook installation](#install-skill--hook-in-one-step-windows-powershell) above. No need to install the skill separately.

For manual invocation only, install directly from GitHub using the [Vercel Skills CLI](https://github.com/vercel-labs/skills).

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

# Uninstall globally (disable/uninstall any registered hook first)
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

## Usage — practical examples

Ask your agent to use `skill-prompt-architect` and describe the result you need. **Hybrid + Auto** is the default configuration; adaptive orchestration selects only relevant optional stages. Explicit Light/Full without orchestration keeps its direct workflow, with the same lifecycle guard. You can select either dimension independently. The default output is a master prompt, not permission to modify a repository. Explicitly request implementation if you want the agent to carry out the resulting plan.

### 1. Let the architect decide (default)

```text
Use skill-prompt-architect for my project. Inspect the available context,
identify whether I need a new build, maintenance, or a new subsystem in an
existing codebase. Choose the appropriate engineering engine, preserve my
requirements, and produce an execution-ready prompt with verifiable acceptance
criteria. Disclose any material unknowns before making technical commitments.
```

### 2. Build a new project from scratch

```text
Use skill-prompt-architect with Greenfield lifecycle and Auto engineering.
Design a modular multi-tenant webhook API in Python. Compare viable persistence
and processing approaches under my budget and deployment constraints. Define
idempotency, tenant isolation, transaction boundaries, retry behavior, and
failure recovery. Include independent concurrency and acceptance tests.
Deliver a master prompt; do not implement the project yet.
```

### 3. Audit and improve an existing repository

```text
Use skill-prompt-architect with intelligent orchestration to act as the senior
software architect of this existing repository.
Inspect the actual codebase, architecture, dependencies, documentation, tests,
implementation status, and existing technical decisions. Identify functional
defects, architectural weaknesses, security risks, scalability bottlenecks,
technical debt, incomplete features, and unnecessary complexity.
Prioritize findings by impact, evidence, implementation cost and regression risk.
Preserve the technology stack, valid architecture, public contracts and working
functionality unless a change is justified and authorized. Design an incremental
improvement strategy with dependency ordering, compatibility, migrations,
regression tests and recovery procedures. Generate an execution-ready plan.
Implement only the changes I authorize and verify them with actual tests and
measurements. Do not rebuild the project or claim unverified improvements.
```

### 4. Diagnose and fix a difficult production bug

```text
Use skill-prompt-architect in Brownfield lifecycle and Auto engineering.
Investigate why background jobs are processed twice after workers restart.
Inspect the current claim, retry, lease and transaction logic. Reproduce the
failure with a deterministic test before proposing a fix. Trace its root cause,
protect existing data and public behavior, and design the smallest coherent
correction. Include concurrent-worker and crash-recovery regression tests.
Separate established findings from hypotheses. Produce a patch-ready prompt.
```

### 5. Scale an existing API using measurements

```text
Use skill-prompt-architect in Brownfield lifecycle. Analyze the existing API
and database under a representative workload. Establish baseline throughput,
latency percentiles, error rates, query plans and resource consumption using
available measurements. Identify actual bottlenecks and compare incremental
optimizations before recommending architectural changes. Preserve correctness
and compare the same workload before and after. Do not introduce a distributed
system or new infrastructure merely to make the design look scalable.
```

### 6. Finish a partially implemented product

```text
Use skill-prompt-architect to inspect this unfinished repository. Reconcile the
requirements, documentation, routes, data models, UI, tests and actual behavior.
Distinguish implemented, partially implemented, missing and unverifiable
features. Identify dependency blockers and produce a prioritized completion
plan with milestones and acceptance tests. Preserve working components and
avoid expanding beyond the agreed product scope. Ask for approval before edits.
```

### 7. Add a new subsystem to an existing platform

```text
Use skill-prompt-architect with Hybrid lifecycle and Auto engineering.
Add a durable notification subsystem to our existing SaaS without replacing
its current authentication, billing or persistence architecture. Inspect
existing event contracts and data ownership. Design the new subsystem within
an explicit boundary and specify integration, idempotency, delivery failures,
backward compatibility and deployment order. Include migration and recovery
checks, and require approval for breaking changes. Generate the master prompt.
```

### 8. Modernize a legacy service incrementally

```text
Use skill-prompt-architect in Brownfield lifecycle and Full mode with orchestration.
Recover the actual architecture of this legacy service. Identify coupling,
unsupported dependencies and maintainability risks with evidence. Compare
incremental refactoring, boundary extraction and replacement only where justified.
Propose compatibility tests, versioned interfaces, phased migration, rollout and
rollback checks. Retain existing behavior and data. Do not authorize a rewrite,
framework migration or dependency upgrade until the plan is approved.
```

### 9. Security hardening and regression protection

```text
Use skill-prompt-architect in Brownfield lifecycle to review the authorization,
input validation, tenant boundaries, secrets handling and trust relationships
of this repository. Reproduce suspected issues safely in an authorized local
environment. Prioritize confirmed risks, recommend targeted corrections and
specify negative, boundary and regression tests. Do not expose secrets or
interact with production systems. Report unverified findings separately.
```

### 10. Migrate a database or API contract safely

```text
Use skill-prompt-architect with Hybrid lifecycle and Full engineering.
Plan a compatible migration of our existing API to a new versioned persistence
boundary. Inventory callers, schemas, historical data, dependencies and current
failure modes. Define invariants, migration sequencing, compatibility windows,
validation on realistic copies, rollback or recovery, and cutover criteria.
Do not run migrations against production or remove old fields without approval.
```

### 11. Make a focused change without overengineering (Light)

```text
Use skill-prompt-architect in Light mode and Brownfield lifecycle.
Create a prompt to add cursor pagination to an existing FastAPI endpoint.
Inspect the current service, models and database queries. Preserve response
compatibility, authorization, ordering and the repository's conventions.
Add boundary and regression tests. Keep the solution proportional and do not
introduce new architecture or dependencies unless necessary.
```

### 12. Design a demanding new integration (Full)

```text
Use skill-prompt-architect in Full mode with orchestration and Greenfield lifecycle.
Create a prompt for a new OpenAI v1-compatible Rust service with independent
specialist coverage, explicit architecture and dependency direction, verified
provider contracts, timeout and cancellation handling, and integration tests.
Preserve the requested stack and constraints. I want to approve the plan first.
```

### 13. Review a pull request before merging

```text
Use skill-prompt-architect in Brownfield lifecycle to review the proposed diff
against the current repository. Trace changed behavior, public contracts,
security boundaries, test gaps and migration implications. Prioritize specific
findings with file and line references, reproduction steps and suggested fixes.
Distinguish blocking defects from optional style improvements. Do not merge,
commit or alter the branch; return a review-ready remediation prompt.
```

### 14. Recover architecture and plan a roadmap

```text
Use skill-prompt-architect to recover the architecture of this existing project.
Map actual component boundaries, dependency direction, data flow, critical
interfaces, deployment assumptions and test coverage. Identify documentation
that disagrees with code, and distinguish observed behavior from inference.
Produce a prioritized technical roadmap for stability, completion and growth,
with measurable milestones and explicit scope exclusions. Do not change code.
```

### 15. Investigate a regression after an upgrade

```text
Use skill-prompt-architect in Brownfield lifecycle and Auto engineering.
Compare the last known working revision with the current revision. Identify
changed dependencies, contracts and runtime behavior; reproduce the regression
with a frozen input and independent checks. Propose a minimal correction or
compatible rollback with verification. Preserve the current unrelated changes
and record failures that already existed before the upgrade.
```

### 16. Non-software tasks and prompt audits

```text
Use skill-prompt-architect to improve this prompt for jewelry product images
from reference photos. Preserve the original piece's design and materials.
Specify lighting, composition, context and fidelity checks. Do not generate
images or impose software lifecycle requirements.
```

```text
Use skill-prompt-architect to audit my existing prompt. Identify conflicting
instructions, missing requirements, unverified skill names and weak acceptance
criteria. Produce a corrected prompt without executing the underlying task.
```

### What you receive

| Output | Purpose |
| --- | --- |
| **Master Prompt** | Task-specific instructions for the execution agent. |
| **Lifecycle & engineering decision** | Requested policy and effective branch; Auto resolves exactly one engine. |
| **Selected Skills** | Verified skill names, roles, and downstream activation phases. |
| **Coverage & Gaps** | Applicable capabilities, assumptions, missing specialists, and explicit fallbacks. |
| **Acceptance criteria** | Concrete checks for determining whether work is complete. |

The skill generates instructions; it does not automatically execute the underlying task or install other skills. Selected skills are recommended for downstream activation, not claimed to have been executed. Output adapts to the language of your request; internal instructions are in English.


## How It Works

```mermaid
flowchart TD
    A[User idea, existing repository or prompt] --> B[Inspect authorized scope and discover capabilities]
    B --> H{Lifecycle policy: Hybrid by default}
    H --> G[Greenfield / Brownfield / Hybrid / conditional]
    G --> C{Engineering mode: Auto by default}
    M[Optional confirmed memory] -. Preferences and relevant experience .-> C
    C -->|Light| L[Original v2.1 workflow]
    C -->|Full| F[Modern v3.x workflow]
    G -. Relevant stages .-> R[Research, requirements and strategy when needed]
    R -. Findings before design .-> L
    R -. Findings before design .-> F
    L --> Q[Mode, lifecycle and selected module audits]
    F --> Q
    Q --> P[Master prompt and selected skills]
    P --> E[Separately authorized downstream execution]
    E -. Explicit feedback and evidence .-> M
```

The architect establishes the project lifecycle from evidence, identifies requirements and available capabilities, inspects relevant skill instructions, selects suitable prompting techniques, resolves conflicts, and defines a task-specific workflow. The execution agent activates the selected specialists at the appropriate stages.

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
| Project lifecycle | Default Hybrid, evidence-based Greenfield/Brownfield/Hybrid selection and final prompt guard. |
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

One request, a proportional workflow. Since v5.1 the entry point links to [operation-specific dispatch cards](skills/skill-prompt-architect/dispatch/) instead of loading every optional operation into the initial instructions. The host identifies material task signals, and the orchestration planner selects relevant stages and their prerequisites. Small self-contained tasks can stay with the lifecycle guard, original engine and a final audit; a complex integration may need research, requirements, strategy, critique and dependency planning.

| Request | Behavior |
| --- | --- |
| Ordinary prompt generation | Adaptive orchestration, Hybrid lifecycle and Auto engineering defaults |
| Direct Light/Full or explicit direct policy | Direct engine workflow with lifecycle guard; explicitly requested optional modules only (normal factual research still applies) |
| Light/Full with orchestration or explicit Auto | Adaptive stages around the resolved original engine |
| Standalone research, benchmarking, memory or planning | Existing independent operation; no unrelated prompt |

New orchestration records use schema 2, binding the lifecycle request and review to the final prompt. Historical schema 1 records remain replayable. The final auditor re-runs the selected module validators against a shared requirements baseline and the actual final prompt. Missing ledgers, incompatible upstream evidence, unresolved material issues, stale fingerprints, and unverified target-token counts block the corresponding readiness claim. The host must still assess meaning, actual evidence, permissions and the original engine's own audit. It does not invoke models, browse, execute tasks, install skills or enable memory by itself. Benchmarks and optimization remain explicit, separately authorized experiments.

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
    <img src="assets/readme/routing-light.svg" alt="Auto routes a default or explicit request to either Light or Full, using matched outcomes, confirmed preferences and task signals. The two engines remain independent." width="100%" />
  </picture>
</p>

Auto is the default dispatcher, not a third generation engine. It uses declared task signals, confirmed scoped preferences and, when available, repeated controlled benchmark evidence for the exact task. A direct Light or Full request always takes priority. Without an explicit engine choice, Auto evaluates task signals, applicable evidence and confirmed preferences. Uncertain or complex tasks may resolve Full; ordinary tasks may resolve Light.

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

> Save Light as my preferred engineering engine for ordinary tasks.

> Record positive feedback for run ID &lt;ID&gt;: the generated API was exceptional. I have not supplied test evidence.

One-time mode requests never change saved preferences. A persistent routing preference requires enabled memory; it is an input to Auto, not a replacement for the Auto policy. Strategies and reflections are isolated by selection mode; older Light experiences are retained but excluded from the restored Light strategy/reflection retrieval. Confirmed preferences and Full history remain available.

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

Set or inspect a confirmed engine preference:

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
