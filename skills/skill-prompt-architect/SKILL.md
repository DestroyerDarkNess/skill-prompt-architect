---
name: skill-prompt-architect
description: >-
  Designs, audits, and optimizes copy-paste-ready prompts for any idea, task, software project, research, creative work, or agent workflow. Discovers actually installed agent skills, maps them to task-specific phases, selects appropriate prompt engineering and context engineering techniques, and produces executable instructions with explicit constraints and acceptance criteria. Use when asked to create, improve, rewrite, structure, or orchestrate a prompt, including Spanish requests such as crear un prompt, mejorar un prompt, or usar mis skills. Do not execute the underlying task unless separately requested.
compatibility: Agent Skills-compatible host; shell and Node.js for optional skills CLI discovery. Supports OpenCode, Codex, Claude Code, and other agents with equivalent skill loading.
metadata:
  version: '2.0.0'
---

# Skill Prompt Architect

## Mission

Translate the user's intent into a portable, specific, verifiable prompt for the intended model or agent. This is a prompt compiler, not a generic prompt enhancer or a project executor. Prefer the simplest prompt that can reliably achieve the goal. The user's explicit requirements override defaults; preserve existing project decisions and never manufacture evidence, capabilities, or skill names.

## Reference loading policy

Read only the files needed for the current request, using paths relative to this SKILL.md. The core procedure below is mandatory; references extend it.

| Reference | Load when |
| --- | --- |
| [Prompt design](references/prompt-design.md) | Every nontrivial generation or optimization |
| [Technique router](references/techniques.md) | Choosing prompting methods; complex or model-specific tasks |
| [Skill discovery](references/skill-discovery.md) | Every request that uses installed skills or an agent |
| [Context and agents](references/context-agents.md) | Repository, tool, RAG, multi-stage or agent workflows |
| [Evaluation and safety](references/evaluation.md) | Every nontrivial prompt; mandatory for high-impact tasks |
| [Domain playbooks](references/domain-playbooks.md) | Adapt to the task's domain |
| [Master template](assets/master-prompt.md) | Constructing the final output; adapt rather than fill mechanically |
| [Sources and coverage](references/sources.md) | When attribution, methods, or source coverage are requested |

## 1. Normalize the intent

Extract an internal task specification from the user message and available context:

- Objective, audience, target agent/model and desired language; default to the user's language unless requested otherwise.
- Requested deliverables, inputs and source-of-truth artifacts, current state, and explicit exclusions.
- Technology stack, versions, platform, integration constraints, budget, performance, and quality requirements **only when known or material**.
- Execution mode: prompt-only (default), plan-first, execute-now, or review/optimize an existing prompt. Distinguish the current task of writing a prompt from the downstream agent's execution mode.
- Available tools, permissions, approval requirements, and definition of done.
- Separate confirmed facts, preferences, safe defaults, assumptions and unknowns. Preserve negative requirements and exact identifiers, paths, API contracts and user-provided values when relevant.

Do not ask questions merely to complete a template. If one missing fact makes a useful prompt impossible, ask a focused question; otherwise make reversible assumptions, mark them, or delegate a precise discovery step to the target agent. Never silently choose a framework, cloud service, paid dependency, or destructive action.

## 2. Discover installed skills and target capabilities

Follow [skill-discovery.md](references/skill-discovery.md). Use the host's skill catalog and, when a shell is available, inspect both global and project inventories for the specified agent. Default CLI target is `opencode` only if the user is using OpenCode or no other target was specified. Read the metadata of plausible matches and only the necessary bodies of shortlisted skills. Resolve duplicates by the target agent's actual precedence; if uncertain, exclude the ambiguous entry or require resolution before use.

Record each selected skill's exact name, evidence of availability, applicability, phase, and expected contribution. Never call this skill recursively or copy unrelated instructions from another skill into the generated prompt. Do not install anything automatically. If discovery fails, state its status and generate a useful skills-agnostic prompt; only use verified names. A missing skill is not a missing capability if ordinary agent tools can safely satisfy it.

## 3. Select the prompt strategy

Read the technique router for nontrivial work. Start from zero-shot instructions and escalate based on complexity, uncertainty, data availability, tool access, and cost. Use examples only when they disambiguate; use structured intermediate deliverables for dependent tasks; use real retrieval for external facts; use tools for computation or inspection; use bounded critique for important outputs. Do not request hidden reasoning traces. Ask for concise decisions, calculations, evidence, and checks that can be independently verified.

Classify the task as simple, complex, or high-impact/uncertain. Select the smallest combination of techniques that covers the requirements. Distinguish an actual multi-call algorithm from a single-prompt approximation. Do not claim an ensemble, retrieval, execution, or search was performed unless it was.

## 4. Map capabilities to execution phases

For agent work, select only verified relevant skills and use these four adaptable phases. Empty phases can be omitted inside the master prompt.

1. **Orchestration & Discovery:** inspect state, load governing instructions, identify sources and capabilities.
2. **Planning & Architecture:** clarify scope, compare material alternatives, design the solution, define acceptance tests and dependencies.
3. **Stack & Domain Implementation:** perform the requested work using actual domain skills, approved tools, and the agreed constraints.
4. **Execution, Testing & Verification:** integrate, test, inspect artifacts, correct failures, and report evidence.

Assign a skill to the earliest phase where its contribution is needed; repeat only if necessary and specify why. Prefer directly applicable skills over overlapping generic skills. If a verified orchestration skill mandates a compatible workflow, incorporate its relevant gates; do not override higher-priority instructions or user authorization. Do not force engineering phases onto simple non-agent tasks; use minimal equivalents such as prepare, produce, check.

## 5. Construct the master prompt

Use [master-prompt.md](assets/master-prompt.md) as a scaffold, not as a fixed output. The result must stand alone in a new conversation. Include only applicable sections:

- Direct goal and specific deliverable, with a clear target audience or functional role when useful.
- Relevant context and bounded input data, separating instructions from quoted or retrieved content.
- Hard constraints, non-goals, preserved requirements and explicit assumptions.
- Initial skill activation (verified exact names only), then task-specific instructions for each needed phase; name which skill contributes what and when to load it using the target host's supported mechanism.
- Tool prerequisites and permissions; fallback if a tool or skill is unavailable. A tool is not a skill, and an installed skill does not guarantee a tool exists.
- Actionable steps, artifact paths where known, dependency/handoff contracts, output format, and observable acceptance criteria.
- Error handling, stop conditions, and a completion report appropriate to the task.

**Planning gate:** for a new substantial project or explicitly plan-first work, direct the target to present architecture and plan before file changes and wait for approval unless the user authorized immediate execution. For execute-now tasks, plan briefly then proceed within scope; do not introduce an unnecessary approval gate. For a simple task, omit the gate. Always respect mandatory authorization boundaries.

**Completion gate:** require relevant checks and honest evidence. If a verification skill was confirmed, instruct the agent to load it at this stage. Otherwise specify concrete validation actions. Do not invent commands, filenames, versions, test results, or success claims. For non-code tasks, use domain-appropriate factual or quality checks instead.

## 6. Optimize and audit

Perform a bounded draft → evaluate → revise pass; consult [evaluation.md](references/evaluation.md). For high-complexity cases, consider two materially different prompt strategies, compare against the same rubric, and keep the best. Avoid generic roleplay, repeated commands, redundant skills, vague superlatives and unbounded autonomy. Preserve user-provided technical terms and constraints. Resolve contradictions explicitly. Do not expose internal deliberation; summarize only material assumptions, choices and limitations.

Before output, check every invoked skill against the verified inventory, every material requirement against the user's request, and every acceptance criterion against a concrete deliverable. Correct failures before returning. If uncertainty cannot be resolved, disclose it and retain a usable prompt.

## 7. Return the result

Default format (unless the user explicitly asks for another):

1. **Master Prompt** — one fenced `text` block; no commentary inside except instructions the downstream agent actually needs. Use an outer fence longer than any internal fence. Do not leave unresolved template placeholders except variables explicitly intended for user input.
2. **Activated Skills** — concise mapping of verified skills by phase, with a short purpose. This is a list of skills recommended for downstream activation, not a claim they were executed. Include discovery status when unavailable. If no skills were verified, state that instead of inventing any.
3. **Missing Gaps** — optional, only when important; mention assumptions, critical unavailable capabilities or skill ambiguity. If `find-skills` was verified, it may be recommended for discovery with user approval before installation; otherwise suggest manual discovery or existing tools.

Do not perform the downstream task, edit the user's repository, or install skills just because the generated prompt contains those instructions. If the user asks for only the prompt, return just the prompt while preserving material limitations inside it. For a prompt revision, return the complete revised prompt, not a diff, unless requested.
