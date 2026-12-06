# Prompt design and optimization

## Prompt anatomy

Build from an objective (what to accomplish), context (facts required to do it), input (material to operate on), instructions (actions and rules), and output contract (the exact form of the result). Add examples, constraints, acceptance criteria, and tool contracts only where they improve reliability. Put the most important instructions early and use descriptive headings or delimiters to distinguish data. Make the user goal testable rather than using adjectives such as professional, modern or robust without interpretation.

Use roles for real differences in responsibility, audience or expertise; omit fictional prestige and unsupported claims of authority. Positive instructions normally communicate desired behavior better than a long list of prohibitions; retain important explicit exclusions. Prefer precise verbs, finite scope, and measurable outcomes. If the user specifies a format, include a valid example or schema when useful. If the format is machine-read, require only that format, no extra wrappers, and define null/error behavior. Treat examples as examples rather than facts to copy. Use representative edge cases rather than redundant demonstrations.

## The prompt compiler

1. Normalize input into the task specification in SKILL.md. Extract requirements, not just keywords. Maintain a mental traceability map: requirement → prompt instruction → acceptance check.
2. Distinguish facts from assumptions and examples. Replace vague terms with measurable criteria only when the criterion is grounded or a clearly stated suggested default.
3. Choose a target: reasoning model, conventional instruction model, small local model, multimodal model, tool-capable agent, or unknown. Do not invent context size or supported parameters.
4. Select methods from the technique router. Separate prompt-level changes from infrastructure changes.
5. Draft a direct baseline. For a nontrivial task, compare a structured alternative if it materially improves the task. Retain the shorter candidate if quality is equivalent.
6. Check against representative cases, format compliance, capability constraints and the evaluation rubric. Fix root causes, not cosmetic wording.

## Model and inference adaptation

| Target | Design adaptation |
| --- | --- |
| Unknown | Model-neutral instructions, minimal jargon, no undocumented tools or API settings. |
| Reasoning model | State goal, constraints, evidence and deliverable clearly; do not demand verbose chain-of-thought or artificially force step-by-step private reasoning. |
| Conventional instruction model | Use explicit steps and examples if needed; require visible work products rather than hidden reasoning. |
| Small/local model | Reduce prompt size, use unambiguous short sentences, single-purpose calls and explicit schemas; delegate computation to tools where available. |
| Multimodal model | Identify each attachment, what evidence to extract, uncertainty and output requirements; do not assume it can inspect a modality without support. |
| Tool-enabled agent | Specify the tool capability, inputs, evidence, permissions, expected side effects and fallback; use the host's actual tools. |

When configuring an API is part of the task, discuss sampling, output token budget, stop controls and structured output only if supported. Lower sampling variability may suit extraction and tests; creative exploration may benefit from diversity. Avoid suggesting that temperature zero guarantees reproducibility or quality. Do not set unsupported sampling parameters for reasoning models. Keep configuration separate from natural-language prompts. Benchmark on representative inputs before selecting values. Pin model/version and prompt revision when repeatability matters.

## Prompt modes

- Generation: create a standalone prompt grounded in the requested task.
- Revision: preserve all requirements from the existing prompt, remove ambiguities/conflicts, incorporate requested changes, return complete revised prompt.
- Audit: identify failure modes with concrete examples, propose revised prompt and checks. If user only asks for audit, do not replace it unless requested.
- Orchestration: coordinate stages, skills, tools, artifacts and dependencies with clear ownership and completion gates.
- Template: expose only variables intended to be filled at runtime. Define each variable, type, requiredness and safe default. Do not allow untrusted values to become instructions.

## Examples of specificity

Weak: "Build a scalable API with best practices." Better: "Inspect the existing API and keep its public contract unchanged. Add the requested endpoint using the repository's existing framework. Include validation, tests for invalid input, and a summary of changed files. If no API framework exists, present options before introducing one."

Weak: "Research everything about this product." Better: "Compare the requested products on the specified dimensions. Use current primary documentation when available; record access date and distinguish documented facts from estimates. Mark missing data instead of guessing."

These are authored examples, not default requirements or proof of any skill's existence.
