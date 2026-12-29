# Shared specialist coverage

Use this pass in Direct and Prompt alongside the selected Light or Full workflow. It makes the existing discovery, selection and audit steps apply to the whole task, including work that crosses domains. The selected engine still owns ranking, equivalence, profiles and engineering depth. Standalone operations follow their own contracts.

## Start from the deliverables and the installed inventory

1. **Identify the work, including what the user did not name.** Trace the requested result from inputs and constraints through decisions, implementation or instructions, and acceptance. Identify affected surfaces, layers and integration boundaries. Search by the capabilities needed to produce and verify that result, not just by words from the request.
2. **Review the effective inventory** using [host-neutral discovery](host-discovery.md). Use the complete native list if exposed, including all pages and verified global and project entries available to the target workspace. Review descriptions across the inventory, then inspect the relevant instructions and dependencies of shortlisted candidates. Do not stop at the first matching skill, restrict selection to previously loaded skills, or open every skill body. In Prompt, use the intended executor's verified inventory; when the executor is unknown or inaccessible, give it a capability-based discovery step instead of assuming the current host's skills transfer.
3. **Select and assign a contribution by capability.** Use the existing engine coverage ledger or proportional working specification to bind each material capability to its requirement, verified skill or fallback, phase, concrete output and acceptance check. Apply the chosen engine's dispositions to real overlap and conflicts. Skills that cover different obligations are complementary; a planning skill, a framework skill, and an artifact reviewer do different jobs. Distinguish verified skills from provisional candidates, and an incomplete inventory from a verified gap. Do not install anything to fill a gap automatically.

## Cover the whole task

Use these groups to find relevant capabilities, not as a fixed roster. Use the selected engine's detailed software or domain playbooks to cover specific obligations. Search the actual inventory for disciplines beyond these groups when they are part of the deliverable.

| Where it applies | Decisions and evidence the architect needs |
| --- | --- |
| Requirements, research and planning | User intent and constraints; sources for material facts; tradeoffs, sequencing and acceptance criteria. |
| Software architecture and code design | System boundaries and data flow; separately, package and component responsibilities, contracts and dependency direction. Check every affected layer and how they connect. |
| Implementation and code quality | Actual language, framework, platform and tooling; dependency choices, maintainability and failure handling. For web work, check current web-platform guidance where applicable. |
| Product and design | Main journey, content, layout, visual language, reusable components, accessibility and interaction states. For UI work use the [Awesome DESIGN.md and UI preflight workflow](../ui-references/workflow.md), including its final anti-slop review. Style references supplement skill selection. |
| Risk and operation | Applicability of security, privacy, data integrity, integration failure, performance and deployment constraints; concrete checks for the risks actually present. |
| Review, polish and verification | Select review by artifact: code review for code, visual/interaction critique and anti-slop for UI, editorial review for writing, evidence or methodology review for analysis. Separately specify the tests or observations that demonstrate acceptance. |

For example, a dashboard backed by an API needs both visual and interaction design and engineering of the client/API boundary. UI guidance alone cannot specify API validation and error contracts; code tests alone cannot establish usable controls or visual fidelity. A backend-only change does not need a visual pass, and a pure writing task does not need package architecture.

## Audit and deliver

Before implementation or issuing a ready-to-build prompt, check that every material requirement maps to a decision or instruction, a responsible capability and an observable check. If no suitable specialist is available, state the concrete fallback or unresolved gap. Correct any material omission before marking the work ready; a named skill or a passing check for another capability does not count as coverage. Keep the depth proportional. This pass adds no approval gate or mandatory separate file.

In **Direct**, load selected skills before their dependent work, apply their relevant guidance, then report their actual contributions with the outcome and verification. In **Prompt**, put real load directives and contributions in the master prompt, in phase order (including review and verification); a recommendation table outside the prompt is not enough. Preserve a requested prompt-only format, and do not say a recommended skill was used by the downstream agent. For a **plan**, show the recommended specialists, the decisions they inform, and how the work will be verified.
