# Master prompt scaffold (internal authoring aid)

Render a standalone prompt in the user's requested language. Remove all inapplicable sections and replace all bracketed fields with grounded specifics. Do not output this scaffold verbatim.

```text
# Objective
[Concrete objective and intended audience/target environment.]

# Context and inputs
[Confirmed project state, references, relevant source-of-truth artifacts.]
[Explicit assumptions and unknowns, only when material.]

# Requirements and boundaries
[Mandatory deliverables, stack, constraints, exclusions, permissions. Define concrete contracts, defaults, boundaries and failure behavior when material; unresolved facts get a bounded discovery rule, not multiple vague choices.]
[Non-goals and compatibility requirements.]

# Skill activation and workflow
[Load verified governing skills through the target host's supported mechanism, if relevant. Verify they are still available; if not, disclose and use the stated fallback.]

## Phase 1 — Orchestration and discovery
[Inspect relevant state and load exact verified skills, with their purpose.]
[Specify expected observations and handling of missing information.]

## Phase 2 — Planning and architecture
[Load selected planning, architecture, codebase-design and contract specialists before their respective design activities; Full never substitutes generic instructions for an available distinct specialist. Light may use a justified concrete residual design procedure, never generic instructions. Separate architecture decisions from package/module design, with depth proportional to scope. Specify architecture artifact: rationale, module tree, responsibilities, dependency direction, interfaces, composition and test boundaries as applicable. Define ordered steps and acceptance criteria.]
[Plan-first approval gate only when applicable; otherwise proceed within authorization.]

## Phase 3 — Stack and domain implementation
[Load language, ecosystem, framework, quality and other selected specialists before their dependent work. Load test-first guidance before implementation if selected. For each selected skill, identify its distinct contribution and expected artifact/check. Perform work within constraints and handoffs.]

## Phase 4 — Execution, testing and verification
[Run appropriate checks or evaluate the deliverable; repair failures within a bounded budget.]
[Load selected test/review/verification skills before their checks. Review code/design, correct findings, then execute final checks and report observed evidence.]

# Output contract
[Exact artifacts, formats, paths or schemas where known.]
[Observable acceptance checks for each material requirement, including negative cases; evidence required, limitations and completion reporting.]
```

For a simple non-agent task, collapse to objective, input, constraints and output/check. For a prompt that should output only JSON or another exact format, define the schema and do not require a separate prose report. For an existing repository, instruct the downstream agent to discover real paths and commands rather than inventing them. For external research, specify sources and citation requirements. For examples, insert original or user-supplied demonstrations only when necessary; keep examples clearly separate from current input.

Before rendering, reconcile the scaffold with the capability ledger: every selected skill must be explicitly activated at the right point, with a contribution and check; every required capability must have coverage or an explicit fallback/gap. Outside the prompt, report mode, profile, selected skills, coverage and material exclusions unless the user requests prompt-only.

## Light-only authoring branch

Use the [Light engineering policy](../references/light-engineering.md) instead of mechanically expanding each scaffold section. Objective → context/assumptions → scoped deliverables and non-goals → four compact phases with exact chosen skills/roles → observable acceptance checks → completion report. Include the binding downstream scope/complexity and conflict directive in L4, and keep optional enhancements out of execution. The executor may choose idiomatic implementation details within the explicit contracts and design envelope. Full continues the scaffold above.
