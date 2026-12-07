# Orchestration CLI and ledger contract

Python 3.9+, standard library. From the installed skill directory:

```bash
python scripts/orchestration.py plan request.json
python scripts/orchestration.py audit delivery.json
```

Both commands accept `-` for stdin, return JSON on stdout, and use exit 0 for planned or ready/conditional attestations, 2 for blocked reports, 1 for invalid input. Input is bounded to 1 MiB by the existing research loader. Use private transient input; do not commit ledgers.

## Request

```json
{
  "schema": 2,
  "scope": "example-project",
  "lifecycle": {"schema": 1, "scope": "example-project", "requested": null, "state": "new", "change": "build", "inspection": "supplied", "basis": "User requested a new project."},
  "requested_mode": null,
  "resolved_mode": "Full",
  "policy": "adaptive",
  "signals": ["external_facts", "material_alternatives"],
  "requested_modules": [],
  "research_access": "public"
}
```

The host resolves the mode using the dispatcher and existing routing workflow. `requested_mode` is null (Auto default), `Light`, `Full`, or `Auto`; `resolved_mode` is Light or Full. The CLI rejects changing an explicit engine but does not replace the existing routing/evidence policy. `policy` is `adaptive` or `direct`; direct only schedules explicitly requested enhancements and their prerequisites. `scope` is a non-sensitive identifier. `research_access` is `none`, `local` (authorized supplied materials/environment), or `public` (authorized local and public read-only investigation). It is not an authorization token. The host must confirm actual access and permissions.

| Signal | Meaning | Adaptive stages |
| --- | --- | --- |
| `material_ambiguity` | Unresolved material intent/scope | Requirements, consistency |
| `external_facts` | External evidence needed to avoid material error | Research |
| `environment_facts` | Actual workspace or tool facts needed | Research |
| `material_alternatives` | Meaningful solution trade-offs | Strategy, research |
| `binding_feasibility` | Material hard cost/resource/integration constraints | Strategy, research, requirements |
| `high_impact` | Important failure, security or operational consequences | Critic, consistency |
| `complex_dependencies` | Significant task dependencies or integration | Planning, requirements |
| `cross_system` | Multiple interacting systems | Planning, critic, consistency, requirements |
| `context_limit` | Actual target context constraint | Context budget |
| `specialist_gap` | Real missing specialist after native discovery | Advisory gap search if authorized |

Allowed `requested_modules`: `requirements`, `research`, `strategy`, `planning`, `critic`, `consistency`, `context_budget`, `skill_gaps`. Any selected research, strategy, planning, critic, consistency or context budget requires the same requirements baseline. Strategy requires research. Schema 2 project tasks include a lifecycle stage before design. Non-project tasks may select only `engine` and `final_handoff`. Historical schema 1 (without lifecycle) remains replayable, not valid for new generation. Explicitly requested gap search without public access is blocked; an incidental gap without permission stays advisory. Research without necessary access is blocked. `plan` returns ordered stages and reason codes, not an executed workflow.

## Delivery audit

The root object has exactly these keys:

- `schema`: 2 for new generation; must match the request schema.
- `request`: the exact request object above.
- `plan_sha256`: `research.digest(plan(request))` (canonical sorted compact JSON SHA-256; not raw file bytes).
- `prompt`: actual final master prompt text.
- `ledgers`: object with the selected module keys below. No unplanned ledgers. Omitted selected ledgers block readiness. Use actual ledgers, not previously printed status reports.
- `mode_audit`: null (unavailable), or `{ "mode": "Full", "prompt_sha256": "<digest(prompt)>", "status": "pass", "summary": "Actual host audit summary" }`. Status: pass/fail/unavailable. This is the original workflow's host attestation, not a Python proof.

| Ledger key | Value |
| --- | --- |
| `lifecycle` | Exact final [lifecycle audit ledger](../lifecycle/ledger.md) for the selected lifecycle stage; its request and prompt must match this delivery. |
| `requirements` | Existing [requirements baseline](../requirements/ledger.md) with matching scope. |
| `research` | Existing [research ledger](../research/ledger.md) with matching scope. |
| `strategy` | Existing [strategy ledger](../strategy/ledger.md) embedding exact baseline and research digests. |
| `skill_gaps` | Existing [gap ledger](../skill-gaps/ledger.md) with the resolved mode. Advisory only. |
| `handoff` | Existing requirements handoff, with exact final prompt, mode and baseline. Required when requirements selected. |
| `planning` | Existing [planning ledger](../planning/ledger.md) with exact final handoff and critic if selected. |
| `critic` | Existing [critic ledger](../critic/ledger.md) with exact upstream fingerprints and delivery digest. |
| `consistency` | `{ "ledger": <existing semantic ledger>, "prompt_sha256": "<digest(prompt)>" }`; see [consistency workflow](../consistency/workflow.md). |
| `context_budget` | `{ "ledger": <existing budget ledger>, "prompt_sha256": "<digest(prompt)>", "final_tokens": 123, "count_method": "target_tokenizer" }`; see [budget ledger](../context-budget/ledger.md). Both block counts and final count require target tokenizer attestations, including framing as required by that workflow. Estimates cannot establish verified budget readiness. |

The auditor calls the actual Python validators, checks shared scope/mode/fingerprints, and reports module statuses. It conservatively blocks partial research, unresolved strategy choices, incomplete review, over-budget or estimated counts, and missing or failing original audits. Conditional statuses are disclosed. It cannot establish that the supplied text or evidence is genuine, that a review was independent, that a tokenizer was actually used, or that all semantic requirements were discovered. The host must verify those facts and never treat this CLI as an independent proof of correctness. No execution, network calls, learning, or automatic prompt edits.
