# Research and decision ledger (schema 1)

`python scripts/research.py plan plan.json` orders a declared plan. `python scripts/research.py audit ledger.json` checks a completed ledger. Both accept `-` (stdin). Exit 0 means a plan or report was produced with no declared mandatory blocker (may be partial); 2 means a budget/required evidence/selected decision blocker; 1 means malformed input or inaccessible file. JSON report status is authoritative, not exit 0 alone. No network, shell execution, database, or automatic source verification. Python 3.9+ standard library only.

## Plan

```json
{
  "schema": 1,
  "scope": "example-api",
  "domain": "technical",
  "budget": {"max_questions": 4, "max_sources": 8},
  "questions": [
    {"id": "Q1", "question": "How is current local time computed independently of observations?", "priority": 5, "required": true, "min_origins": 1, "primary_required": true, "max_age_days": 90}
  ]
}
```

Domain: `technical`, `scientific`, `repository`, `market`, `environment`, `general`. Scope is an approved non-sensitive alias. Priority 1–5, higher first; required questions always precede optional ones. `min_origins` 1–8; `primary_required` means at least one supporting declared non-secondary source (the agent must assess actual authority for the claim); `max_age_days` 0–3650 or null for a genuinely stable fact. Age is since observed, not publication; the host must verify the applicable version and effective date. Up to 64 questions, 128 source records, input at most 1 MiB. Counts are ledger budgets, not enforced limits on host network requests. A plan reports scheduled/deferred IDs and a canonical SHA-256. Change the plan only transparently and regenerate its hash.

## Ledger

The top-level object has exactly `schema: 1`, `plan` (the full plan), `plan_sha256` (from `plan`), `sources`, `claims`, `decisions`. All records have unique IDs within their collection. The following example fragments are illustrative, not actual research evidence.

Source record:

```json
{
  "id": "S1", "kind": "official", "origin": "python-docs",
  "locator": "https://docs.python.org/3/library/zoneinfo.html",
  "title": "Python zoneinfo documentation", "access": "inspected",
  "observed_on": "2026-12-07", "published_on": null, "revision": "Python 3 documentation (example)"
}
```

Kinds: `official`, `standard`, `paper`, `repository`, `dataset`, `observation`, `user`, `secondary`. Access: `inspected`, `unavailable`, `not_inspected`; the last two require null `observed_on` and `revision`. Inspected sources require an actual observed date and a revision/version or explicit edition/observation label. Dates must not be in the future; publication may be null if unknown and cannot follow observation. `origin` groups the same upstream evidence; multiple URLs or anchors with one origin count once. Duplicate locators are rejected. Locators are sanitized HTTP(S) URLs without credentials, query or fragment, or `local:alias`, `test:alias`, `user:alias`, `document:alias`. For sensitive/private evidence use an approved alias, not the actual locator. The CLI never fetches or confirms any locator.

Claim record:

```json
{
  "id": "C1", "question_id": "Q1", "statement": "A timezone-aware local clock is needed for current time.", "material": true,
  "evidence": [{"source_id": "S1", "anchor": "Using ZoneInfo", "stance": "supports", "paraphrase": "The library supplies IANA timezone objects for datetime calculations."}]
}
```

Stance: `supports`, `contradicts`, `context`. Each entry must refer to a declared source and concrete anchor. Use paraphrases, not full source content. `context` never counts as support. Uninspected and expired observations never count as fresh support. Fresh contradiction yields `contested` (if support exists) or `contradicted`; stale contradiction yields `needs_revalidation` absent fresh contradiction. Otherwise enough distinct supporting origins and the primary requirement yield `supported_attestation`; else `insufficient`. A question is supported only with at least one material claim and all material claims supported. The host must attest materiality honestly and verify that claims answer the actual question. Unscheduled questions cannot have claims. A required unresolved/deferred question blocks the report. Optional unresolved questions yield a partial report, not a false success.

Decision record (requires at least two alternatives):

```json
{
  "id": "D1", "question_ids": ["Q1"], "requirement_ids": ["R1"],
  "alternatives": [
    {"id": "A1", "label": "Calculate local time", "disposition": "viable", "rationale": "Independent of weather observations.", "claim_ids": ["C1"]},
    {"id": "A2", "label": "Reuse observation time", "disposition": "rejected", "rationale": "Not necessarily the current instant.", "claim_ids": ["C2"]}
  ],
  "selected": "A1", "rationale": "Satisfies R1 without external clock dependency.",
  "risks": ["Wrong representative timezone"], "validation": "Test a fixed UTC instant with known IANA offsets."
}
```

Here C2 must be supplied as a separate claim linked to Q1. `selected: null` defers the decision. Alternative dispositions are `viable`, `rejected`, `unknown`. A selected alternative must be viable and all alternatives must have supported claim links and non-unknown dispositions; linked questions must be supported. The checker validates local links but cannot validate external requirement IDs, semantic relevance, authenticity, completeness, independence or whether a rejected alternative's rationale is sound. The host must inspect these. Required questions may be resolved without any decision where research is factual only. Decision-only deferral gives a partial report. An unresolved selected decision blocks. Reports include plan and ledger canonical hashes; they detect accidental changes, not signatures or proof against forged input.

No fields permit raw content or executable commands. Free-text fields are bounded but not a secret detector: sanitize input and use approved aliases. The report contains IDs, statuses and fingerprints rather than the input text. Do not persist without authorization; a hash is not encryption. The report is a local review artifact and does not automatically update any memory or engine.
