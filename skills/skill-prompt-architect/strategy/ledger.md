# Strategy ledger (schema 1)

Use Python 3.9+ standard library from the installed skill directory. Read [workflow](workflow.md) first. This stateless checker re-runs both upstream audits; it does not invoke an LLM, research online or execute a project. Commands accept a UTF-8 JSON file or `-` (stdin), at most 1 MiB. Outputs are JSON; exit 0 = report produced (including conditional, trade-off or unselected candidate), 1 = malformed/inaccessible input, 2 = blocked. Inspect the report status; exit 0 is not approval or an independently verified solution.

```bash
python scripts/strategy.py feasibility ledger.json
python scripts/strategy.py compare ledger.json
```

## Envelope

| Field | Contract |
| --- | --- |
| `schema` | Integer 1 |
| `baseline` | Entire schema-1 [requirements baseline](../requirements/ledger.md) |
| `baseline_sha256` | Canonical SHA-256 of that baseline |
| `research` | Entire schema-1 [research ledger](../research/ledger.md) |
| `research_sha256` | Canonical SHA-256 of that research ledger |
| `criteria` | 1–64 unique criteria, fixed before comparison |
| `criteria_sha256` | Canonical SHA-256 of the frozen criteria array |
| `alternatives` | 2–16 distinct alternatives with unique IDs and labels |
| `selection` | `{ "alternative_id": null, "rationale": "Reason or pending decision.", "authorization": [] }`; use an ID only when making a choice |
| `research_decision_id` | Optional existing research decision ID when this comparison concerns that decision; alternative IDs must match and linked requirements must be active |

Canonical hashes use `research.digest`: `sha256(json.dumps(value, ensure_ascii=True, sort_keys=True, separators=(',', ':'), allow_nan=False).encode('utf-8'))`. Embedded scope aliases must match. IDs use the research ledger's identifier format. The checker recalculates both audits on the current date and rejects hash mismatches. Hashes detect inconsistent revisions, not authenticity or authorization; use trusted frozen copies. The host verifies semantic linkage, unit comparability, criteria legitimacy and actual consent. Do not persist raw briefs or prompts without explicit permission; use sanitized authorized inputs. The report contains identifiers, statuses, numeric preference values and risk summaries, not raw sources or prose.

## Criteria and assessments

A criterion has exactly `id`, `label`, `kind`, `requirement_ids`, `unit`, `limit`, `rationale`. `requirement_ids` references at least one existing requirement. Hard criteria must cover all active requirements and deferred/excluded IDs; a scope guard for an excluded or deferred feature must be boolean. A preference can reference only active requirements.

| `kind` | `unit` | `limit` | Assessment `value` |
| --- | --- | --- | --- |
| `required` | null | null | boolean (true means compliance) or null |
| `maximum` | nonempty comparable unit | finite number | number <= limit passes, null = unknown |
| `minimum` | nonempty comparable unit | finite number | number >= limit passes, null = unknown |
| `minimize` | nonempty comparable unit | null | lower numeric value preferred, null = unknown |
| `maximize` | nonempty comparable unit | null | higher numeric value preferred, null = unknown |

Example criterion: `{"id":"budget","label":"Monthly operating budget","kind":"maximum","requirement_ids":["R1"],"unit":"USD/month","limit":0,"rationale":"User explicitly requires no recurring cost."}`. Only use that threshold if it is actually supported by the baseline.

Every alternative has `id`, `label`, `description`, `assessments`, `dimensions`, `risks`. `assessments` contains exactly one row per criterion: `{ "id": "budget", "value": 0, "claim_ids": ["C1"], "rationale": "Evidence-backed assessment for the same workload and period." }`. IDs reference claims in the embedded research ledger. All claim links must have supported attestations for a non-null measurement to count as backed; otherwise it is unknown, not a pass or fail. Numbers must be finite, absolute value at most 10^15, and cannot be JSON booleans. The host ensures numeric precision is appropriate, claims actually establish the value, and bounds are not invented. Use integer minor currency units for exact monetary boundaries if needed. For ordinal preferences document the scale and support each value; ordinal scores are not observations unless independently measured. Do not use unsupported values to rank alternatives.

## Dimensions and risks

`dimensions` contains exactly one row for each ID: `technical`, `economic`, `resources`, `integration`, `operational`, `security`, `legal`. Each row has `id`, `status`, `rationale`, `claim_ids`. Status is `feasible`, `infeasible`, `unknown` or `not_applicable`. The first two need current supported claims; unknown blocks, and not applicable requires a reason, no risk entries in that dimension and no claim IDs. The host must review the legitimacy of applicability.

Each `risks` item has exactly:

```json
{
  "id": "K1",
  "dimension": "security",
  "description": "A concrete material risk.",
  "inherent": "high",
  "residual": "low",
  "state": "controlled",
  "treatment": "Evidence-backed control.",
  "claim_ids": ["C2"],
  "validation": "Independent acceptance check.",
  "authorization": []
}
```

Severities: `low`, `moderate`, `high`, `critical`. States: `open`, `controlled`, `accepted`. Open cannot lower inherent severity. Accepted requires one or more exact source spans in the original baseline, from request/confirmation (see requirements ledger anchors); other states must have empty authorization. Missing/contradicted/stale risk evidence blocks clearance. Critical residual risks always block; high residual risks block unless accepted with authorization. Open low/moderate risks, moderate/high residual risks or accepted risks produce warnings; a controlled low-risk item with supported evidence may clear without warnings. These are conservative workflow rules, not a risk calculator; the host must check risk severity and actual effectiveness. No approval can bypass mandatory criteria.

## Selection and interpretation

Hard failures give `infeasible_attestation`; unsupported hard criteria/dimensions/risk give `unresolved`; feasible with residual warnings gives `conditional_attestation`; otherwise `feasible_attestation`. `feasibility` reports per-alternative findings and upstream statuses without selecting. `compare` excludes infeasible options, blocks on unresolved contenders or incomplete preference values, and compares eligible candidates by Pareto dominance. Maximum residual warning severity is a separate ordinal axis (no warnings, low, moderate, high). A candidate with a higher maximum warning severity cannot dominate one with a lower severity. Distinct warning types are not ranked and require review. If no preferences are supplied, equally feasible choices remain a trade-off unless maximum warning severity differs.

The result is `candidate_available` for one non-dominated option with no declared selection, `tradeoff_required` for multiple, `review_ready_attestation` for a supported selected candidate, `conditional_attestation` for a selected candidate with disclosed conditions or partial upstream results, or `blocked`. Selection outside the frontier blocks. Multiple frontier candidates require an authorization span that the host verifies actually authorizes the choice/delegates the trade-off. A linked research decision with a different selected ID blocks until reconciled. Do not use a selection field to fabricate authorization, bypass unresolved questions or hide material risks. No automatic persistence or generation.
