# Master prompt scaffold (internal authoring aid)

Render a standalone prompt in the user's requested language. Remove all inapplicable sections and replace all bracketed fields with grounded specifics. Do not output this scaffold verbatim.

```text
# Objective
[Concrete objective and intended audience/target environment.]

# Context and inputs
[Confirmed project state, references, relevant source-of-truth artifacts.]
[Explicit assumptions and unknowns, only when material.]

# Requirements and boundaries
[Mandatory deliverables, stack, constraints, exclusions, permissions.]
[Non-goals and compatibility requirements.]

# Skill activation and workflow
[Load verified governing skills through the target host's supported mechanism, if relevant. Verify they are still available; if not, disclose and use the stated fallback.]

## Phase 1 — Orchestration and discovery
[Inspect relevant state and load exact verified skills, with their purpose.]
[Specify expected observations and handling of missing information.]

## Phase 2 — Planning and architecture
[Select architecture, define steps and acceptance criteria appropriate to the task.]
[Plan-first approval gate only when applicable; otherwise proceed within authorization.]

## Phase 3 — Stack and domain implementation
[Perform task-specific work with relevant skills, constraints and handoffs.]

## Phase 4 — Execution, testing and verification
[Run appropriate checks or evaluate the deliverable; repair failures within a bounded budget.]
[Use verified review/verification skills where appropriate.]

# Output contract
[Exact artifacts, formats, paths or schemas where known.]
[Evidence required, limitations and completion reporting.]
```

For a simple non-agent task, collapse to objective, input, constraints and output/check. For a prompt that should output only JSON or another exact format, define the schema and do not require a separate prose report. For an existing repository, instruct the downstream agent to discover real paths and commands rather than inventing them. For external research, specify sources and citation requirements. For examples, insert original or user-supplied demonstrations only when necessary; keep examples clearly separate from current input.
