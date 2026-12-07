# Consistency ledger (schema 1)

The CLI is a deterministic checker of declared normalized constraints, not a natural-language parser or an LLM judge. It never runs commands, calls the network or writes memory. All names and anchors use short identifiers (letters/digits/underscore/dot/colon/hyphen). Use a shared key for the same property, identical units and scope. Distinguish exclusive choices (`formatter.primary`) from multiple independent capabilities. IDs are unique across all arrays. Links point to requirement IDs; anchors identify source lines/sections in the private review context. JSON is limited to 1 MiB; each collection has at most 256 entries.

```json
{
  "schema": 1,
  "requirements": [
    {"id":"R1","anchor":"user.L2","key":"countries.minimum","op":"ge","value":195},
    {"id":"R2","anchor":"user.L3","key":"runtime.offline","op":"eq","value":true}
  ],
  "directives": [
    {"id":"D1","anchor":"prompt.L20","key":"countries.minimum","op":"ge","value":195,"origin":"required","links":["R1"]},
    {"id":"D2","anchor":"prompt.L21","key":"runtime.offline","op":"eq","value":true,"origin":"required","links":["R2"]}
  ],
  "acceptance": [
    {"id":"A1","anchor":"prompt.L42","key":"countries.minimum","op":"ge","value":195,"links":["R1"]},
    {"id":"A2","anchor":"prompt.L43","key":"runtime.offline","op":"eq","value":true,"links":["R2"]}
  ],
  "facts": [],
  "review": {
    "intent":{"status":"pass","anchor":"review.intent"},
    "semantics":{"status":"pass","anchor":"review.semantics"},
    "feasibility":{"status":"uncertain","anchor":"review.feasibility"},
    "dependencies":{"status":"pass","anchor":"review.dependencies"},
    "scope":{"status":"pass","anchor":"review.scope"},
    "security":{"status":"pass","anchor":"review.security"},
    "acceptance":{"status":"pass","anchor":"review.acceptance"},
    "evidence":{"status":"uncertain","anchor":"review.evidence"}
  }
}
```

- `op`: `eq` for a boolean, short token or number, `ge`/`le` for finite numeric bounds. No fuzzy comparisons, unit conversion, or inference across distinct keys. Pairwise contradictory constraints on a shared key fail. A linked directive or acceptance check must imply its requirement; weaker bounds and absent coverage fail. Several constraints that jointly prove an equality should also be represented by an explicitly justified equality in the ledger. Do not encode nonexistent checks as evidence.
- `origin`: `required`, `necessary`, `default`, or `optional`. Optional means explicitly deferred/non-active. Active required or necessary work without any requirement link fails; an unlinked default warns. Links do not alone prove relevance: review the actual rationale in the scope check.
- `facts`: each has `id`, `anchor`, and `status` (`observed`, `assumed`, `unverified`, `deprecated`). Observed claims also require `checked_on`, `expires_on` (UTC ISO dates), and `evidence_ref` (short reference identifier, not a URL or raw evidence). A stale or uncertain claim warns; a known deprecated claim fails. Observation is declared, not independently verified by the CLI. Choose a relevant expiration, not an arbitrary distant date.
- `review`: eight named categories from [workflow.md](workflow.md), with `status` (`pass`, `fail`, `uncertain`, `not_applicable`) and `anchor`. Missing categories warn; explain each not-applicable judgment separately in the report.

Run `python scripts/consistency.py ledger.json` or pipe a JSON document into `python scripts/consistency.py -`. Output: findings (`code`, `severity`, `ids`), counts, and limitations. Exit 0 is `declared_checks_pass`, 1 `fail`, 2 invalid input, 3 `review_required`. Even exit 0 does not prove that the ledger faithfully represents the original input. No source code, raw prompts, private data or evidence artifacts should be written to a public ledger.
