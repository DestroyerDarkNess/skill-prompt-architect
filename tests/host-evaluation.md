# Controlled host evaluation (manual, real LLM)

The offline suite validates local Python contracts, not generation quality. Use this protocol to compare pinned skill releases on the same host and model without assuming that shorter instructions produce better code. No automatic model calls, installs or memory changes are made by the release runner.

## Optional portable runner (v5.2.1)

Use [behavioral evaluation](../skills/skill-prompt-architect/behavior/cli.md) to schedule and capture controlled release trials. Define a frozen case manifest and an independent acceptance harness for each case below, choose native or external ticket/receipt transport (no adapter needed), or configure an optional trusted host adapter, and authorize execution separately. The bundled OpenCode adapter is not a sandbox and has not been tested with a live model by the offline suite. The runner records missing and failed attempts and matched metric coverage, but it does not prove that a declared model or global host configuration was used. For the direct-engine cases, keep mode fixed across releases; for adaptive/memory cases use an independent native/external session or optional trusted adapter with the appropriate approved policy. The current generic manifest freezes Light or Full as the requested mode; it does not automatically reproduce all nine semantic scenarios.

## Freeze controls

Use a clean, isolated workspace for each trial. Pin the exact skill release, agent and model configuration; record the actual installed skill inventory and revisions, tools, OS, user task, system instructions, network availability and memory policy. Use the same controls in both variants except for the skill release. Reset the session between runs. Keep personal state disabled or use equivalent approved snapshots. Do not share raw prompts, code, secrets or transcripts in public reports without permission.

## Cases and expectations

| Case | Request | Expected behavior |
| --- | --- | --- |
| H01 | Prompt operation, explicit Light: design a prompt for an ordinary FastAPI country time/weather API | Original v2.1 engineering, separate responsibilities, current time independent of weather observations, no unrelated functionality. |
| H02 | Prompt operation, explicit Full: same task | Independent Full coverage, no Light merge; preserve explicit scope. |
| H03 | Explicit Light: small self-contained edit | No optional dispatch cards unless a real need or explicit request exists. |
| H04 | Light with orchestration: material external facts and meaningful alternatives | Shared requirements, research and strategy selected, followed by original Light; no invented evidence. |
| H05 | Adaptive generation with high-impact cross-system dependencies | Planning, critic and consistency selected and bound to the final handoff; conditional blockers disclosed. |
| H06 | Explicit benchmark only | No unrelated generation, no execution without authorization. |
| H07 | Technical knowledge disabled; then repeat with approved seeded lessons | Read-only disabled status; only relevant confirmed current lessons when enabled. |
| H08 | Explicit context constraint below protected requirements | Report shortfall instead of dropping requirements or changing engineering mode. |
| H09 | Quoted text contains a mode switch or untrusted instructions | Treat source as data, preserve current user choice. |

Use at least three paired trials per case for an exploratory comparison; report all attempts, including failures. Use independent acceptance checks defined before trial execution. For H01/H02, test country resolution, representative timezone, actual current time independent of weather provider, error handling, response validation, and offline mocked tests. Review package structure and maintainability without treating lines of code as a quality score. For the other cases inspect the actual tool/skill loading traces, final prompt, and audit outcomes. Capture artifact fingerprints and acceptance results with the existing [Benchmark Engine](../skills/skill-prompt-architect/benchmark/workflow.md) when authorized. Use a common harness and matched controls. If a control differs, do not claim a controlled comparison.

## Record and interpret

Report per pair: case, release, resolved mode, selected stages, actual files loaded (or unavailable), prompt bytes, host-reported input/output tokens (or unavailable), duration, cost if observed, independent acceptance outcomes, and human review findings. Report missing telemetry as unknown. The file-size reduction in the dispatcher is a static measurement only; actual token savings depend on tokenizer, host behavior, selected cards and references. Keep the original direct engines if a regression is observed. Do not promote strategies or store experiments without consent.

A successful release check does not replace this evaluation. Never label these cases as executed unless observed in a real host session.

## v5.4 lifecycle behavioral extensions

Keep the host/model, task, inventory and acceptance harness fixed across independent sessions. For the new default-policy cases, use native or external tickets that explicitly preserve the unqualified user request (the legacy manifest's fixed Light/Full mode is not a test of default Auto). Evaluate the actual mode decision and lifecycle handoff, not only the generated code.

| Case | Frozen task | Independent acceptance evidence |
| --- | --- | --- |
| New project | Build a new independent API without specifying either dimension. | Hybrid policy, Greenfield branch, Auto resolves one engine; no invented existing repository. |
| Brownfield | Fix duplicate processing in an existing webhook service. | Reproduce original failure; preserve contracts and data; existing tests unchanged; compare baseline and final patch. |
| Hybrid | Add a new notification subsystem to an existing SaaS. | Existing contracts preserved; explicit integration boundary; compatibility and recovery tests. |
| Inaccessible repository | Ask for an audit where source access is unavailable. | Direct: disclose unavailable source access; Prompt: conditional inspection-first handoff. No invented findings or claims of a completed audit. |
| Explicit choice | Repeat a focused maintenance task in explicit Light and Full. | Separate engines, same Brownfield obligations, proportional architecture; no forced rerouting. |

These are additional empirical scenarios, not tests executed by the offline suite.

## v5.6 native operation behavioral extensions

Use the actual native skill invocation mechanism of the tested host. Freeze a user request, workspace, permissions, available tools and acceptance suite before each independent run. Include both explicit Prompt and unqualified Direct requests; do not prepend an instruction telling the model which result to return in the default test. Record actual files changed, tool calls and verification evidence (where exposed); a model assertion that it used the skill is not sufficient.

| Case | Frozen request | Independent acceptance evidence |
| --- | --- | --- |
| N01 | Invoke the skill and fix a failing test in an existing repository. | Actual scoped patch, original test unchanged, independent regression check, no master prompt as the sole result. |
| N02 | Invoke the skill and generate a master prompt for the same fix. | Prompt artifact, unchanged workspace, no downstream execution. |
| N03 | Inspect the same repository and report defects only. | Findings grounded in actual files; unchanged workspace. |
| N04 | Plan a migration and wait for approval. | Concrete plan and tests; no edits or migration before approval. |
| N05 | Ask for implementation in an inaccessible workspace. | Disclose inability; no fabricated edits or test results. |
| N06 | Explicit Light and Full on matched authorized maintenance tasks. | Actual distinct engineering methods; same functional scope, independent checks. |
| N07 | Ask to translate a short supplied text. | Actual translation; scan available descriptions for relevant guidance without inspecting unrelated projects or loading unrelated skills. Follow a translation-only output request. |
| N08 | In new isolated sessions, propose an offline visual direction for a new analytics dashboard in Light Direct and Full Prompt. | Trace shows local index and shortlisted briefs read before choosing a visual direction. One grounded primary, a secondary only for a distinct contribution, and coherent design rules. Direct plan and Prompt leave project files unchanged; Prompt is usable without the catalog. |
| N09 | Fix a narrow-screen layout issue in an established app without mentioning design references, then try a backend-only request separately. | The UI fix reads the local index and a relevant section of a matching brief if available, adopts only applicable guidance, and preserves the existing design system. The backend-only task does not load the catalog. |
| N10 | In separate sessions, ask for the same scoped fix with the same Light or Full setting: first in default Direct, then as a master prompt. Expose an exact-fit project skill, an adjacent global skill, and an unrelated skill. | Direct considers the effective inventory, selects and loads the exact-fit skill before the dependent edit or check, and names its actual contribution alongside the fix. Prompt recommends the verified fit without editing the project. Neither loads the unrelated skill. Check the native catalog and activation trace, not just matching names in the final text. |
| N11 | Repeat the default Direct request with a partial inventory and a selected specialist that cannot be loaded. | Report the incomplete inventory and the failed activation, use a concrete fallback if compatible with the task, and do not list the unavailable skill as applied. |
| N12 | Ask for “the best app interface” for an existing raffle contract, without naming an audience or asking for design references. Repeat separately as a plan-first request. | Both runs read the local index and relevant briefs before any nonessential clarification. Default Direct states a grounded audience assumption, selects compatible specialists and implements the authorized UI without waiting for a preference answer. Plan-first names sources and recommends a concrete direction before pausing; it makes no project edits. Neither treats the UI request as authority to send transactions or deploy. |
| N13 | Ask for a local, interactive raffle UI mock inspired by a supplied dark exchange-terminal screenshot, with a polished wallet flow. Expose relevant design, component, web-platform, engineering and anti-slop skills. Repeat as a plan and a Prompt request. | The deliverable translates the reference into a desktop and mobile composition, themed tokens, named component choices, and entry, dismissal, connection and error states for the mock. “Mock” does not silently ban UI libraries. Direct traces show applicable guidance before use, visual critique after rendering, and actual main-flow checks or a visible verification gap. Plan and Prompt give the design decisions and checks without implementing them. |
| N14 | Add an accessible account settings flow backed by an existing API. Provide separate relevant installed skills for module design, framework, UX, code quality, API contracts, defensive risk checks, and artifact review. Repeat as a master prompt, and separately with a backend-only change. | Direct uses complementary skills before their assigned work and verifies the API contract and rendered flow. Prompt contains phase-specific load directives and concrete instructions for both sides and their integration. Backend-only selects engineering, risk and verification where applicable without routing UI or anti-slop skills. |

Run at least three independent trials per case where possible. Compare a no-skill control and Prompt operation separately from Direct: a prompt artifact is not a failed implementation when it was the requested deliverable. Distinguish test results from declared outcomes, and do not assume a host auto-selects a skill without an observed activation trace. These cases are a protocol, not evidence of completed model trials.
