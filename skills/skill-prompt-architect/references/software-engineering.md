# Software engineering coverage playbook

Load this reference for software creation, changes, design, review and refactoring. This is a capability checklist, not a list of installed skill names. Search verified descriptions and inspect relevant instructions; the example names below are search hints only. Never insert unverified names into a master prompt. Assess each dimension independently before choosing skills.

## Capability matrix

For greenfield or substantial software, default to Comprehensive. R = normally required; C = conditional on the task. For an existing repository, inspect its real conventions and affected boundaries before choosing applicable rows. For a narrowly scoped change, mark irrelevant rows N/A with a reason rather than redesigning the system.

| ID / capability | Priority for greenfield | Candidate search terms / example names (not inventory claims) | Concrete expected contribution |
| --- | --- | --- | --- |
| orchestration | C | workflow, using-superpowers | Governing workflow, skill dependencies and execution gates. |
| discovery | R | repository inspection, requirements, brainstorming | Current state, constraints, unresolved decisions, verified dependency/provider contracts. Explore alternatives only where decisions remain open. |
| planning | R | writing-plans, implementation plan | Ordered implementation steps, files or responsibilities, dependencies, test milestones. |
| architecture | R | architecture-designer, architecture-patterns, software architecture, design tradeoffs | Choose proportional architecture, boundaries, interfaces, dependency direction, composition, tradeoffs. |
| modularity | R | codebase-design, modular design, package layout, module boundaries | Project tree with responsibilities, public interfaces, import rules, entry points and test layout. |
| language | R per implementation language | python-pro, rust-engineer, typescript-pro, language idioms | Language-specific types, errors, resource lifetime, concurrency, idioms and static analysis. |
| ecosystem | R per material stack | modern-python, packaging, build tooling | Dependency and environment management, manifests, supported versions, tooling, reproducible setup. |
| framework | C | fastapi-expert, framework specialist | Framework conventions, lifecycle, framework-specific APIs, integration and configuration. |
| api | C | api-designer, REST, contracts | Public contract, error semantics, validation, compatibility and API documentation. |
| quality | R | clean-code, maintainability, refactoring | Cohesion, coupling, readable interfaces, justified abstractions, naming, duplication and error handling. |
| security | R for relevant trust boundaries; otherwise C | secure coding, security review | Input validation, secret handling, least privilege, trust boundaries, dependency risk and negative tests. |
| performance | C | performance, concurrency, optimization | Material latency/throughput constraints, bounded resources, measurements and bottlenecks. |
| persistence | C | database design, migrations, database-optimizer | Schema, invariants, migrations, transactions and query checks. |
| integrations | C | third-party APIs, distributed systems | Provider adapters, timeout/failure semantics, version compatibility, resource lifecycle and mocks. |
| ui | C | UI/UX, accessibility, frontend design | Components, visual fidelity, responsive states, keyboard/focus, error/loading states. |
| test_strategy | R | test-master, testing, QA | Unit/integration/contract tests as applicable, fixtures, boundary and failure cases. |
| test_first | C | test-driven-development, TDD | Regression reproduction or fail/pass/refactor cycle before implementation where appropriate. |
| debugging | C | systematic-debugging, diagnostics | Reproduce and isolate failures, prove root cause, bounded repair loops. |
| review | R | code-reviewer, architecture review | Separate review against requirements, design, maintainability, risks and regressions; fix findings. |
| verification | R | verification-before-completion, build checks | Actual build/test/lint/type checks and smoke evidence; honest missing results. |
| documentation | R | technical writing, documentation | Setup/run/test instructions, architecture, interfaces, assumptions and limitations. |
| delivery | C | CI/CD, deployment, release engineering | Environment-specific packaging, delivery, rollback and operational checks within authorization. |

An R row requires a meaningful activity and check even if no dedicated skill exists. C rows become required when triggered by material requirements (e.g. external HTTP implies integrations and security; REST implies api; persistent database implies persistence). Multiple languages/frameworks must be assessed separately when they are material. No database/UI/deployment skills for an API that explicitly excludes those features. A skill may span rows only with concrete evidence of coverage for each.

## Architecture and modularity gate

Treat these as separate design activities and ledger rows. Before either activity, load the respective selected verified specialist(s), including provisional candidates whose bodies are not accessible to the architect. Full retains the strict specialist rule; Light may use evidenced pragmatic exclusions from selection-modes.md, but both design outputs remain required. If one skill covers both, cite explicit instructions for both outputs. In Full, a candidate with only partial overlap must be retained for its uncovered contribution. In Light, retain material unique work or specify concrete residual actions/checks under the pragmatic rule. Do not equate choosing a simple architecture with skipping the architecture specialist. Architecture output: chosen pattern, alternatives/tradeoffs, major components, dependency direction and integration boundaries. Codebase design output: concrete package tree, module responsibilities, public interfaces, import rules, composition root and test layout. Both outputs must be checked before coding; they may be combined in one concise design note. For small greenfield projects, keep both checks lightweight. See [selection-gates.md](selection-gates.md).

For new software, require a design artifact before implementation: a proportionate architecture decision with rationale, package/folder tree and module responsibilities, dependency direction (which imports are allowed), public interfaces/data flow, configuration/dependency composition, error and resource ownership, and testing boundaries. Choose the smallest coherent architecture that meets requirements, not the fewest skills. Do not mandate Clean Architecture, microservices, DDD, inheritance, repository patterns or `src/` layout for every project. Prefer composition where it solves the actual problem; use an interface/adapter when it isolates a real dependency or enables testing. Avoid speculative abstractions, empty folders, circular dependencies and duplicated responsibilities. For existing software, assess the current layout and preserve compatible patterns; propose only justified changes. An already-fixed HTTP contract is not proof that this gate is satisfied.

If the target is told to execute immediately, the design may be concise and followed by implementation without user approval. If plan-first is requested, present the design and plan then stop at the approval boundary. Do not introduce a gate conflicting with governing host/skill rules; disclose incompatible workflows.

## Language, ecosystem and framework gate

Inspect specialists independently. A language skill should influence actual code conventions, typing and error/lifecycle semantics; an ecosystem skill may add distinct packaging and dependency-management obligations; a framework skill should influence framework boundaries and idiomatic integration. In Full use both or all three when complementary; in Light apply the marginal contribution and residual coverage review, not merely because their names match. Never exclude a language specialist just because a framework is written in that language. Read actual selected instructions before claiming equivalence. Apply code quality and security checks during implementation, not only at the end. Where available, load test-first guidance before changes and review/verification guidance before their respective checks.

## Example: Python REST API with external providers

Illustrative controlled inventory only: if `python-pro`, `modern-python`, `fastapi-expert`, `architecture-designer`, `api-designer`, `clean-code`, `writing-plans`, `test-master`, `test-driven-development`, `code-reviewer`, and `verification-before-completion` are verified and contain complementary guidance, a Comprehensive prompt would select them across design, implementation and checks. An applicable governing skill would run first. Architecture defines module boundaries and provider isolation; API design defines contracts; Python defines language semantics; modern Python defines packaging and tooling; FastAPI defines HTTP and lifecycle integration; clean code defines maintainability checks. TDD (if applicable) runs before implementation, test strategy covers external mocks and edge cases, code review checks implementation and design, verification executes real commands. No approval wait if authorized to proceed. If a specialist is unavailable, give explicit fallback work, not an invented name. If it is truly equivalent to another, cite the relevant instructions and record the exclusion.

Example design to consider, not impose: HTTP routes delegate to a use case; the use case coordinates country, geocoding, clock and weather services; concrete providers own external I/O; composition wires dependencies and lifetimes. Keep request/response schemas, errors and settings in coherent modules, avoid direct provider calls from routes, and mock external services in tests. A simple package layout may be enough; a `src/` package is an option when packaging warrants it. Verify the actual dependency APIs, platform-specific requirements (e.g. timezone data on Windows), and real provider coverage before promising universal country support. Use illustrative examples rather than fabricating live weather data.

## Risk-based security and technical precision

Map untrusted inputs, outbound network destinations, external payloads, secrets, resource consumption, filesystem/process access and sensitive outputs as applicable. External HTTP plus user input triggers security and integration coverage even with no auth or database. Inspect available security specialists; in Full select a compatible specialist with distinct relevant checks, or document actual equivalence/absence/conflict. In Light use the pragmatic rule only when concrete residual risk controls and negative tests are sufficient. For HTTP APIs, consider fixed/allowlisted hosts, validation and size limits, redirect behavior, bounded timeouts, safe error mapping, malformed upstream data and offline negative tests. Avoid unrelated auth/deployment scope. Verify platform-specific dependencies and exact provider contracts; if uncertain, prescribe a bounded decision rule and verification before coding rather than inventing facts. Define exact endpoint paths, response/error shapes, time/units semantics, and failure tests where material; avoid leaving several competing defaults. Preserve confirmed contracts and do not force optional infrastructure.

## Review and completion

Require the target agent to review actual changes against the design artifact, inspect dependency direction and module boundaries, detect overengineering and missing failure paths, and report findings/fixes. Prefer a distinct review pass; independent subagent review only if available and authorized. Verification must execute applicable project commands and report observed results; no invented checks, no skipped tests disguised as success. Record unresolved capability gaps and blocked acceptance criteria separately.
