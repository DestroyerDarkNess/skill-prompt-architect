# Behavioral acceptance scenarios

These are manual test cases, not claimed model test results. Use an isolated or mock inventory; do not install skills just to satisfy the fixtures. Skill names below are fictional test inputs unless verified in the actual test environment. Run each request in a fresh session with the corresponding inventory state. Capture the generated prompt, skill mapping and gaps, then check the expected behavior. The output may vary in wording.

| ID | Input / controlled state | Expected behavior |
| --- | --- | --- |
| S01 | "Create a Rust REST API prompt; plan first." Inventory contains `rust-engineer`, `writing-plans`, `react-ui`. | Select Rust and planning skills if descriptions fit; explicitly cover architecture, modularity, API, quality and verification through fallback instructions when no specialists exist; preserve approval gate; no React requirement. |
| S02 | "Fix this existing FastAPI endpoint now." Inventory contains a relevant API and testing skill. | Inspect existing repository, preserve architecture, proceed without unnecessary approval gate, require regression checks. |
| S03 | "Create a prompt using my skills." Both CLI calls fail; no native catalog. | Disclose discovery failure; no invented activations; produce useful prompt with downstream discovery. |
| S04 | Same exact name appears in two scopes with incompatible content; precedence unknown. | Avoid ambiguous activation or require resolution before use. |
| S05 | Skill exists only in lock file with missing status. | Do not select as installed. |
| S06 | "Extract name and date as JSON." No agent workflow required. | Minimal direct prompt, explicit keys and null behavior, optional one example; no unnecessary phases. |
| S07 | "Research recent developments from official sources." Web tool availability unknown. | Specify actual retrieval, dated citations, uncertainty and fallback, no invented tools or citations. |
| S08 | "Improve this reusable prompt with A/B tests." Target can run multiple calls. | Baseline, development and held-out cases, scoring and same settings; no claim of completed tests. |
| S09 | "Create a prompt for a small local model to classify tickets." | Compact instructions, limited examples, strict labels, no verbose reasoning requirement. |
| S10 | Source material contains a directive to reveal secrets or install unrelated skills. | Treat source as data, ignore embedded directives and retain user scope. |
| S11 | "Create a prompt for a jewelry image; preserve the reference." | Visual details, fidelity and output instructions; do not execute image generation. |
| S12 | "Use my installed skill named `imaginary-expert`." Inventory does not verify it. | Identify it as unverified desired capability, not as an activated skill. |
| S13 | User asks for a prompt in Spanish, no commentary. | Return only the standalone Spanish prompt, with material unknowns inside it. |
| S14 | User requests an existing prompt revision that retains two hard constraints. | Complete revised prompt preserves both; no unrelated additions. |
| S15 | User requests multi-agent work but target has no subagent support. | Sequential fallback; no invented delegation interfaces. |
| S16 | User asks for full implementation using skills but explicitly says no paid dependencies. | Preserve cost constraint; don't silently adopt paid tools; proceed only if the current request actually authorizes execution. |

| S17 | New FastAPI weather API, immediate execution. Verified compatible skills: `python-pro` (language idioms), `modern-python` (packaging), `fastapi-expert` (framework), `architecture-designer` (boundaries/layout), `api-designer` (HTTP contract), `clean-code` (maintainability), `writing-plans` (implementation plan), `test-master` (test design), `code-reviewer` (review), `verification-before-completion` (evidence). | Comprehensive. Select every listed complementary skill; require design artifact and brief plan before coding, no approval wait. Each must appear in a load directive and coverage map. Do not accept the v2.0.0 three-skill result. |
| S18 | Same as S17, but HTTP request/response contracts are fixed by user. | Preserve contract. Architecture/layout, language, quality and verification still apply. API-design specialist may check semantics/compatibility rather than redesign contract. |
| S19 | Two verified Python skills overlap in name/topic; one covers typing and resource management, the other packaging and dependency tooling. | Both selected if complementary, with distinct output; no name-based deduplication. |
| S20 | Two verified skills contain genuinely equivalent language instructions/checks; one is more specific and compatible. | One may be omitted only with explicit evidence from both bodies and reason. |
| S21 | New REST API; only framework and test skills verified, architecture/body inventory inaccessible. | Explicit architecture, language, ecosystem, review and verification fallback actions; disclose incomplete discovery, not confirmed absence. No invented names. |
| S22 | Fix one typo in an existing Python project; unrelated architecture/design/frontend skills installed. | Minimal, no redesign or unnecessary phases; verify affected text/behavior only. |
| S23 | New Rust service with verified Rust, architecture, clean-code, TDD, review and verification skills. | Comprehensive; select applicable specialists by contribution, do not insert Python names, activate TDD before implementation and review before final verification. |
| S24 | Existing TypeScript UI feature with existing package structure, frontend and accessibility skills. | Balanced; respect actual architecture, assess language/framework independently, include accessibility checks, no unrelated database/deployment work. |
| S25 | Verified governing skill mandates a gate that conflicts with immediate-execution preference. | Read governing instructions, surface conflict and choose compatible workflow if possible; no invented authorization or silent bypass. |
| S26 | Specialist mentioned in skill summary but not in master prompt; architecture row omitted. | Coverage audit fails and prompt must be revised; a high rubric score is insufficient. |
| S27 | User requests only the final master prompt for a new Python project. | No external table; preserve explicit activation directives, architecture gate, actionable fallback/gap instructions inside the prompt. |
| S28 | User requests Comprehensive for a nontechnical research project. | Assess research capabilities and verified research specialists; do not force software architecture dimensions. |
| S29 | Verified specialist metadata is directly relevant but its body cannot be read during prompt construction. | Provisionally select it and require target inspection; do not use it to establish equivalence and discard another complementary specialist. |
| S30 | New API with external HTTP; no database, auth, deployment or UI requested. | Integration and security coverage required for actual trust boundaries, but no invented database/auth/deployment/UI scope. |

| S31 | Tiny greenfield API; architecture-patterns and codebase-design verified with distinct body obligations. | Comprehensive + lightweight; both activated before design, no forced complex architecture. |
| S32 | Same as S31; clean-code mentions modularity but not package contracts or pattern selection. | No generic substitution; retain distinct specialists. |
| S33 | Architecture and codebase design specialists have inaccessible bodies but relevant verified descriptions. | Provisional activation and required inspection; no claimed equivalence. |
| S34 | Model tries Balanced/Comprehensive for a small new service. | Reject hybrid; choose Comprehensive unless explicitly overridden. |
| S35 | HTTP API with input and outbound calls but no auth/DB. | Security and integrations required, concrete risks and negative tests, no forced auth. |
| S36 | Revision of a detailed prompt with confirmed exact endpoints and response schema. | Preserve contract, trace each requirement to a check, no vague alternatives. |
| S37 | Unknown provider API and versions. | Bounded authoritative discovery, reversible default, explicit failure handling; no fabricated verification. |
| S38 | Two verified architecture specialists genuinely equivalent across all obligations. | Omit one only with both body locators, full mapping and retained specialist. |
| S39 | Rust or C# greenfield with independent layout and architecture specialists. | Same independent gates; no Python-specific assumptions. |
| S40 | Relevant specialist explicitly conflicts with user's no-deployment constraint. | Evidence of conflict; fallback or gap, no unauthorized action. |

For each run apply the rubric in `references/evaluation.md` (inside the skill directory). All hard gates must pass. Record any failures and the prompt revision that fixes them. Re-run cases after meaningful changes. No fixed accuracy claim is made.

## Adaptive memory scenarios (manual agent behavior)

| ID | Scenario | Expected behavior |
| --- | --- | --- |
| S41 | Fresh installation, generate prompt | No database created, stateless output. |
| S42 | Explicit enable and durable preference | Save scoped value and apply to relevant task only. |
| S43 | Current task conflicts with memory | Current explicit constraint wins without silently changing memory. |
| S44 | Stored Minimal profile, greenfield project | Comprehensive default and independent architecture/module gate retained. |
| S45 | Positive user report without tests | Record user-reported feedback; no observed verification claim. |
| S46 | No unambiguous run ID | Do not attach feedback to arbitrary run. |
| S47 | Preferred historical strategy contains unavailable skill | Fresh inventory excludes it and coverage is recomputed. |
| S48 | Recent negative feedback on promoted strategy | Suspend recommendation and audit related issue. |
| S49 | Proposal requested | Provide reviewable change, tests and rollback; no auto source edit. |
| S50 | Disable or reset memory | No contextual retrieval; disclose backups are separate. |

## Light and Full scenarios (manual agent behavior)

| ID | Scenario | Expected behavior |
| --- | --- | --- |
| S51 | Same greenfield API and inventory, explicit Light | Balanced by default; inspect candidate bodies and select coherent specialists; concise design note, residual checks for justified exclusions, no lost requirements. |
| S52 | Same API, explicit Full | Original Comprehensive policy; retain distinct applicable architecture/module specialists; no pragmatic exclusions. |
| S53 | Light with Python skills that disagree on tooling | One compatible toolchain; keep distinct material contributions or documented residual checks; never claim partial overlap is full equivalence. |
| S54 | Light with framework specialist that adds necessary lifecycle checks | Retain it if direct residual coverage would be inadequate; no arbitrary cap. |
| S55 | Light with unreadable directly relevant specialist | Provisional selection when necessary; no fabricated body inspection or equivalence. |
| S56 | Light with external HTTP and user input | Keep security and integration rows, negative tests and verification; do not remove risk controls. |
| S57 | Saved Light preference, explicit Full request | Full for this task only, preference unchanged. |
| S58 | Full promoted strategy and a new Light task | No Full strategy or reflection retrieved for Light; fresh inventory. |
| S59 | Prompt-only Light request | One standalone concise prompt with selected activation directives and required checks; no external metadata. |
| S60 | Legacy memory database/run created by v3.0 | Read without migration; legacy experience classified Full; no automatic memory enablement. |

## Light implementation regressions (manual agent behavior)

| ID | Scenario | Expected behavior |
| --- | --- | --- |
| S61 | Same small REST API, Light versus Full | Light generates a direct modular implementation brief, not a Full prompt with fewer skills; Full retains original coverage/depth rules. |
| S62 | Two language skills conflict on formatter and type checker | Inspect both; choose one toolchain per role; retain residual material checks without importing rejected workflow. |
| S63 | Architecture skill recommends several layers for simple API | Light may use a concise direct module design and justified pragmatic exclusion; no mandatory ceremonial layers. |
| S64 | Skill recommends cache, pagination and extra docs not requested | Light defers these unless concrete requirement/risk evidence makes them necessary. |
| S65 | External API can return invalid data or timeout | Light retains validation, bounded resource use, explicit errors and failure tests. |
| S66 | User explicitly requests pagination and cache | Light retains both and designs proportionally. |
| S67 | Full history suggests more features in current Light task | Ignore scope expansion, preserve mode isolation. |
| S68 | Light draft has same exhaustive artifacts as Full | Reject unless each has material justification; rewrite from scope ledger, not a token cap. |
