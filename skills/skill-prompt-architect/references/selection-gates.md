# Selection, architecture and prompt specificity gates

This reference is normative for nontrivial agent workflows. Apply the gates in order, before numerical scoring. They strengthen the coverage-first rules; they do not prescribe particular installed skill names, software patterns, or a minimum skill count. Keep the original 18-technique router independent of this process.

## G1 — One mode, one profile, separate design depth

Resolve mode using [selection-modes.md](selection-modes.md). The G2 strict specialist-retention and full-equivalence rules below describe Full; in Light the documented `pragmatic` exception is allowed with inspected evidence, residual coverage and reason. All other gates apply in both modes.

Use an explicit user-selected profile if valid. In Full, otherwise select Comprehensive for greenfield software (even small), substantial redesign, complex integrations or high-risk work; Minimal for narrow/simple tasks; Balanced for remaining multi-step tasks. Never emit a combined label. Record depth separately as lightweight, standard or deep, based on actual implementation complexity and risks. A small new API in Full is Comprehensive + lightweight, not Balanced/Comprehensive. In Light, use the profile defaults in selection-modes.md. A profile cannot erase a required competency. No automatic approval wait for authorized execute-now work.

## G2 — Independent specialist search and disposition

1. Inventory the target host and distinguish complete, partial and unavailable discovery. Record scope and verified names. Before drafting, independently query descriptions and instructions for each applicable capability. For software use all 22 dimensions, splitting per language/stack as appropriate. Architecture and codebase layout are separate mandatory rows for greenfield/substantial redesign. Search by responsibilities and synonyms, not a fixed list of names. Examples such as architecture-patterns and codebase-design are search hints only.
2. For each plausible specialist inspect the relevant body sections, including necessary referenced instructions. Record evidence (exact skill name, section or local source locator, concise obligation summary). Do not treat a description as proof of equivalence. If body access fails but verified metadata is directly relevant, provisionally select the specialist and require the target to inspect it before the activity. Do not claim inspection occurred. Resolve incompatibilities with user scope and governing constraints; if incompatible, record the actual conflicting requirement and fallback. Never load or execute unrelated instructions during prompt construction.
3. Give each relevant candidate exactly one disposition: selected, provisional, equivalent, incompatible or not_applicable; Light additionally permits pragmatic, as specified in selection-modes.md. For equivalence, identify the retained specialist, evidence from BOTH bodies and map all material obligations, artifacts and checks. Partial overlap is not equivalence. Generic prompt prose, low complexity, token cost, same language, and another broad skill are not valid substitutes. In Full, if there is even one distinct relevant obligation, select the specialist, constrain its depth, and activate progressively. If body access is absent, equivalence is not allowed. Unverified candidates are not activations.
4. A required capability with no compatible verified specialist gets a concrete fallback or unresolved gap; distinguish confirmed absence from incomplete inventory. Do not mark generic coverage as equivalent or fully specialist-covered. A candidate rejected for a genuine conflict may use a fallback, but disclose the conflict and preserve user requirements. If body inspection downstream invalidates a provisional candidate, repeat the coverage check for that row before proceeding.

## G3 — Design before implementation

For greenfield and substantial redesign, require two independent outputs (may be one short document):
- Architecture: chosen pattern, alternatives and rationale, dependency direction, components/interfaces, boundaries and error/resource ownership.
- Codebase design: actual package/folder tree, responsibilities, public interfaces, allowed imports, composition/configuration, test boundaries. No empty layers or speculative abstractions.

Activate selected verified specialists before their activities, not only in an appendix. In Light, an evidenced pragmatic exclusion may use concrete manual design outputs/checks instead. If no applicable skill exists, require the same concrete outputs manually. Check both outputs against requirements before code. Activate language/ecosystem/framework skills before implementation and TDD before the first relevant change if selected. Review the resulting code against both design outputs before final verification. Do not redesign an existing repository without a task-specific reason.

## G4 — Risk-triggered coverage

Derive security and integration requirements from actual trust boundaries. User-controlled input + outbound HTTP, untrusted files, process execution, secrets, data stores or public exposure are examples. Absence of auth/DB/deployment is not a reason to dismiss security. Match relevant specialist(s) by risks; define concrete controls and negative tests, even when no specialist is available. No invented scope or generic security theater.

## G5 — Specificity and requirements traceability

Build a compact requirement ledger from confirmed intent and material derived requirements: ID, origin (confirmed/derived/default), instruction, acceptance check. For revision, compare old/new ledgers and preserve all confirmed requirements, constraints and validated facts unless user changes them; do not regress specificity simply to shorten the prompt. Do not elevate old assumptions to confirmed facts. Resolve uncertainty in this order: supplied evidence, authoritative documentation when available, safe reversible default, bounded downstream discovery rule with success/failure conditions. Only ask when no useful safe prompt is possible.

For an API, where material, define route names, method, request fields, response fields/types or example shape, error statuses, time/units semantics, dependencies, provider selection and failure handling. Choose one coherent contract, not "or equivalent" for a fixed requirement. When technical facts are unknown, require the agent to verify real APIs/versions/platform support before coding; specify what to do if the check fails. Examples are illustrative unless actually measured. Do not arbitrarily pin versions, introduce optional caching/auth/storage, or manufacture source verification to appear precise. Define acceptance checks for happy paths, boundary inputs, failure modes and actual verification. For nonsoftware tasks use domain-specific evidence and output checks.

## G6 — Independent final audit

In Light only, also apply [L1–L5](light-engineering.md): scope freeze, winning approach, minimal coherent architecture, distinct implementation brief and anti-expansion audit. When feasible use the checker with `--strict-light`; this does not change the Full ledger or policy.

Compare the drafted prompt with the inventory, candidate dispositions and requirement ledger. Every selected/provisional name needs an explicit load directive before the dependent activity and a concrete contribution/check. Every required row must have selected specialists, evidenced equivalence, explicit fallback or disclosed gap. Check actual text for contradictions, omitted names, missing gates, vague contracts and unjustified exclusions. Revise failed gates before returning; if blocked, state the gap instead of claiming pass. Keep user-facing output concise: one mode + profile + depth, compact coverage/exclusion evidence, material assumptions. Prompt-only requests keep essential directives in the prompt. Do not expose private scratch work.

### Optional executable check

If a shell and Python 3 are available, use `scripts/audit_plan.py` with a temporary JSON ledger as described in [audit-ledger.md](audit-ledger.md). Run it before output for substantial software when feasible; otherwise apply G1–G6 manually. The checker validates declared relationships, not actual skill-body meaning or truth of claims; manually compare evidence and final prompt. Do not install Python just for this check, modify the user's project, or claim execution when unavailable.
