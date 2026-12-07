# Semantic Consistency — optional review layer

Use only when the user requests a semantic audit, or explicitly asks for an audit of a newly generated prompt. It is not a third generation workflow. Generate with the selected independent engine first; never load the other engine. Review the prompt against the original request, actual environment, and inspected skill bodies. Do not execute the underlying task. No external research or code execution is implied by a review; use trusted tools only within the authorized scope.

## Procedure

1. Freeze the original request and distinguish mandatory requirements, prohibitions, necessary correctness/security work, reversible defaults and explicitly deferred options. Identify every material requirement with an ID and an anchor in the original input. Never turn a preference into an unconditional requirement.
2. Read the draft end to end. Extract active directives and acceptance criteria with anchors, preserving the source wording in the temporary review context. Normalize only comparable properties into common keys, units and scopes. For example, `coverage.percent` and `countries.minimum` are different keys. Optional work is truly optional only if the prompt explicitly forbids implementing it now. If the prompt contains an active instruction, never mark it optional to silence a finding.
3. Build the declared ledger described in [ledger.md](ledger.md), including all material requirements, linked constraints, acceptance criteria and material external claims. Unrepresentable semantics stay in the manual review, not invented booleans. If a requirement is qualitative, encode a clearly described property as an equality and manually inspect the actual text and verification method. Do not invent evidence. Use stdin or a private temporary file; never publish the ledger by default.
4. Perform the following semantic checks using the actual sources, recording pass/fail/uncertain/not_applicable and a meaningful anchor for each. A pass is the agent's assessment, not an independent proof. If the needed source is unavailable, mark uncertainty.

| Category | Check |
|---|---|
| intent | Preserve requested behavior, exclusions, execution/approval policy, language and deliverables. |
| semantics | Distinguish concepts with similar names, units, time semantics, boundary conditions and meaning of outputs. |
| feasibility | Verify material dependencies, platforms, availability, versions, provider contracts and resource assumptions; distinguish observation from assumption. |
| dependencies | Resolve conflicting skill/tool instructions into one coherent approach; inspect actual skill bodies and identify required vs optional capabilities. |
| scope | Look for unsolicited features, layers, documents or constraints; do not sacrifice required modularity or functionality to simplify. |
| security | Check trust boundaries, secrets, untrusted inputs, authorization and foreseeable risks proportional to the task. |
| acceptance | Requirements must have meaningful independent checks; verify thresholds, negative paths and evidence of execution, not merely echoed instructions. |
| evidence | Identify unsupported, stale or deprecated technical claims. Revalidate material claims using authoritative sources or observed tests when possible. |

5. Run `python scripts/consistency.py <ledger.json>` from the installed skill directory (or use its actual resolved path). Exit 0 means declared checks pass, 1 means failures, 2 invalid input, 3 unresolved review/warnings. If unavailable, perform the manual review and explicitly report the CLI was not run. Never claim the CLI interprets free text or verifies sources.
6. Return concise findings with original request/draft anchors, impact, proposed corrections and verification needed. Mark deterministic ledger findings separately from human/agent semantic assessments. No invented scores or automatically persisted prompt text.
7. For an explicitly requested audit of a generated prompt, correct only justified defects within the selected engine; re-run that engine's existing audit and the consistency review after edits. For an audit-only request, do not rewrite unless asked. Never alter archived Light or Full instructions, impose new mandatory architecture, remove requested features, or optimize by number of skills/files/lines.

Examples of findings: an acceptance threshold of 190 when the requirement is 195; a fixed weather observation timestamp used as the real current time; a chosen formatter contradicting another mandatory formatter; an offline requirement that depends on online-only runtime data; an unverified deprecated endpoint; a new optional cache accidentally mandated. Only the normalized constraint cases are mechanically detectable. No arbitrary keyword search is a substitute for semantic review.
