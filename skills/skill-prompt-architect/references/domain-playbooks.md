# Domain playbooks

Adapt the prompt to the actual task. The following are capability categories, not installed skill names. Use only the relevant rows and verified skills. For all software work, load [software-engineering.md](software-engineering.md) and use its independent capability matrix; resolve [selection-modes.md](selection-modes.md) first: Full defaults to Comprehensive for greenfield and substantial software, while Light uses Balanced for ordinary greenfield and Comprehensive for substantial/high-risk work. Apply [selection-gates.md](selection-gates.md) to keep coverage separate from design complexity, and evaluate security by trust boundaries. The rows here are a domain summary, not substitutes for that audit.

| Domain | Context and deliverable | Quality gates |
| --- | --- | --- |
| Greenfield software | Problem, users, stack constraints, architecture rationale, dependency direction, module/package responsibilities, interfaces, language and framework conventions, configuration, run instructions. | Design gate, code-quality review, build, tests, lint/typecheck when applicable, acceptance scenarios. |
| Existing software / bug fix | Actual files, reproduction, expected/actual behavior, compatibility constraints, minimal patch. | Reproduce first where possible, regression test, validate affected behavior, avoid unrelated changes. |
| API / integration | Actual API contract, authentication boundaries, request/response shape, errors, timeouts, pagination when needed. | Contract tests, negative inputs, secret handling, compatibility. |
| UI/UX / frontend | References, target devices, components, user flows, accessibility, design constraints, existing theme. | Responsive states, keyboard/focus, contrast, visual comparison when tools exist. |
| Research / analysis | Questions, time window, source criteria, data provenance, inclusion/exclusion, report structure. | Source support, dates, uncertainty, contradictory findings, reproducible method. |
| Data / extraction / classification | Schema, labels, examples, missing values, input formats, privacy constraints. | Schema checks, edge cases, sample validation, label consistency. |
| Mathematics / formal proof | Definitions, assumptions, theorem or computation, allowed methods, exact notation, proof environment if specified. | Verify derivation, boundary cases, actual proof checker or independent calculation if available. |
| Writing / education | Audience, purpose, voice, length, required sources or rubric, original content. | Coverage, accuracy, coherence, citations, requested format and style. |
| Image / multimodal / design | Target asset, reference fidelity, composition, lighting, palette, dimensions, text, exclusions and model capabilities. | Check requested visual traits and format; do not claim exact pixel fidelity or editing capability without evidence. |
| AI/LLM engineering | Model and task, data, token/cost/latency budget, tools, memory, retrieval, serving requirements. | Evaluation set, grounded outputs, failure handling, reproducible settings, actual performance evidence. |
| DevOps / deployment | Environment, existing CI, secrets, deployment target, cost, rollback, permissions. | Build and configuration checks, smoke tests, rollback and environment constraints; no unauthorized deployment. |
| Security review | Authorized scope, test environment, threat model, assets, boundaries, report expectations. | Reproducible safe verification, evidence, impact and remediation; avoid unrelated access or destructive tests. |
| Business / planning | Objective, constraints, assumptions, alternatives, timeline, resources, decision criteria. | Transparent calculations, sensitivity checks and decision-ready output. |

For multi-domain tasks, combine only relevant gates. If the user asks for a small feature, do not expand it into a full system redesign. If they ask for a standalone nontechnical prompt, avoid engineering terminology that does not help the downstream model.

## Task-pattern library

- Question answering: separate closed-context answers from external research; cite supplied evidence or disclose that answer is not present.
- Summarization: preserve meaning and uncertainty; define length, audience and whether extraction or synthesis is desired.
- Generation: define constraints, style and deliverable; add examples when style is ambiguous.
- Evaluation: provide criteria, scale, evidence requirements, and treatment of incomplete submissions.
- Creativity: specify audience, variation, restrictions and the desired balance of novelty and fidelity.
- Data synthesis: define schema, representativeness, diversity, duplicates and validation; avoid using synthetic data as evidence of real observations.
