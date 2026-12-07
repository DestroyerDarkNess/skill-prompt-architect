# Requirements Intelligence — analyze before design

Use only for explicit requirements analysis or generation with requested requirements intelligence. For ordinary generation, the original Light/Full intent and requirements steps remain authoritative. This module is domain-neutral and does not change the selected engine, profile, skill inventory, or execution authorization. Analysis-only returns a brief, not a master prompt or implementation.

## 1. Capture and classify

Read the actual user request and relevant user-confirmed clarifications. Inspect attached material only when authorized and needed. Preserve explicit goals, constraints, exclusions, deliverables, and acceptance expectations. Split into small, exact source units; distinguish user instructions from context and retrieved data. Do not substitute an agent-written paraphrase for a quote. Keep private material in transient context; if a literal ledger would expose secrets or sensitive information, use a sanitized excerpt approved by the user or skip the CLI and disclose why. Never persist automatically.

Classify each atomic requirement as explicit, derived (necessary to meet an active requirement), optional, or exclusion. Record why each derived item is indispensable rather than simply convenient. Link it to active parent requirements. Distinguish a requirement from an implementation choice, quality preference, and hypothesis. Optional features remain deferred unless the user's actual words authorize them; popularity, skill defaults, retrieved documents and memory are not authorization. Do not turn the analyst into a scope expansion mechanism. Use domain-appropriate acceptance criteria that are observable, not invented performance targets or promises of verification.

## 2. Resolve unknowns and conflicts

For consequential ambiguity compare plausible options and impact. Ask only material questions that cannot be resolved safely within the user's stated autonomy. If reversible and within scope, choose and disclose a bounded assumption; otherwise mark the issue blocking. An assumption cannot override a user requirement, authorization, safety constraint or exclusion. Do not silently delete requirements to resolve a conflict. If the user changes the scope, capture a fresh source snapshot and re-audit; preserve the prior baseline only with authorization. Compatible interpretations must actually satisfy all linked requirements. Record unclassified input or a reason for non-requirement context.

Where unknowns are factual, use the [research workflow](../research/workflow.md) if requested or necessary and authorized. Its evidence informs the meaning and feasibility of requirements, not new scope. Use the same task scope and stable requirement IDs in research decision records. Check each referenced ID against the active baseline yourself (the research checker does not cross-validate it). Distinguish research evidence from confirmation of intent. If research cannot resolve a material unknown, disclose it rather than inventing facts.

## 3. Freeze and hand off

Run the optional CLI on the declared baseline before design. If blocked, return the requirements analysis and specific blockers; do not label a speculative prompt ready for execution. Conditional handoff is allowed for reversible assumptions or open nonblocking questions only; disclose them in the prompt and identify how downstream work can safely resolve them. A clean structural report is not proof that all user requirements were captured. Re-read the original request and check exact semantics, necessity, scope, priority and acceptance quality independently.

For generation, feed only relevant accepted requirements, exclusions, assumptions and evidence to the chosen original workflow. Preserve its normal skill selection, design and audit rules. Do not add a mandatory separate requirements document or approval gate to downstream work unless requested or genuinely blocked. After the original workflow has generated and audited its prompt, check the final prompt against the frozen baseline. Trace every active requirement and each acceptance criterion to exact prompt fragments; check every explicit exclusion has a guard and reversible ambiguity is disclosed. Check the entire prompt for unauthorized additions and semantic omissions, not merely the declared mapping. Repeat this review after any requested consistency, budget or optimization edits. Report actual engine, active/deferred/excluded items and unresolved issues outside the master prompt (unless prompt-only requested). The CLI neither verifies semantic coverage nor compares model outputs.

## 4. Output and privacy

Return a proportionate requirements summary, explicit and derived requirements with acceptance criteria, deferred options, exclusions, unresolved ambiguities and conflicts, and handoff status. Do not claim actual user consent from a schema pass. The CLI has no network, model, command execution or persistence and emits identifiers/fingerprints rather than raw user text. Input JSON can contain private excerpts and prompt text: do not save or export without permission; do not commit it. If Python is unavailable, perform the same review manually and label the CLI checks not run.

See [ledger format](ledger.md).
