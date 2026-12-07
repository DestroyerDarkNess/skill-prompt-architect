# Requirements ledger v1

Run from the installed skill directory with Python 3.9+ (standard library only):

```bash
python scripts/requirements.py baseline baseline.json
python scripts/requirements.py handoff handoff.json
```

`-` reads JSON from stdin. Exit 0 = structurally review-ready or conditional attestation, 2 = blocked findings, 1 = malformed input or inaccessible file. No output file is written. The input limit is 1 MiB. IDs are bounded ASCII identifiers. Text must be bounded; ordinary ledger statements are single-line. Source units and prompt may be multiline. No external source is fetched. Hashes use `research.digest(value)` (SHA-256 of canonical JSON, UTF-8, sorted keys, ASCII escaping, no extra whitespace); they bind declared snapshots, not independently authenticated user messages. For example, in the installed skill directory: `python -c "import sys; sys.path.insert(0,'scripts'); import research,json; print(research.digest(json.load(sys.stdin)))"` with the value as JSON on stdin. Python character offsets are zero-based, end-exclusive, not byte offsets.

## Baseline

```json
{
  "schema": 1,
  "brief": {"scope": "example", "inputs": [
    {"id": "U1", "kind": "request", "text": "Return the current local time."},
    {"id": "U2", "kind": "request", "text": "No database."}
  ]},
  "brief_sha256": "<digest of brief>",
  "requirements": [
    {"id": "R1", "statement": "Return the current local time.", "kind": "explicit", "disposition": "required", "anchors": [{"source_id": "U1", "start": 0, "end": 30, "quote": "Return the current local time."}], "parents": [], "rationale": "User request.", "authorization": [], "acceptance": ["Return timezone-aware current time."]},
    {"id": "R2", "statement": "Resolve a valid timezone.", "kind": "derived", "disposition": "required", "anchors": [], "parents": ["R1"], "rationale": "Local time requires the correct timezone.", "authorization": [], "acceptance": ["Reject unsupported timezones explicitly."]},
    {"id": "R3", "statement": "Add a dashboard.", "kind": "optional", "disposition": "deferred", "anchors": [], "parents": ["R1"], "rationale": "Not necessary for time retrieval.", "authorization": [], "acceptance": []},
    {"id": "R4", "statement": "Do not introduce a database.", "kind": "exclusion", "disposition": "excluded", "anchors": [{"source_id": "U2", "start": 0, "end": 12, "quote": "No database."}], "parents": [], "rationale": "User exclusion.", "authorization": [], "acceptance": []}
  ],
  "nonrequirements": [], "ambiguities": [], "conflicts": []
}
```

Replace the hash placeholder with a computed digest. `brief.inputs` contains exact small source units with unique IDs and kind `request`, `confirmation` or `context`. Each unit must be referenced or classified via `nonrequirements: [{"source_id":"U3","reason":"Background context only"}]`. A unit-level check cannot ensure every clause is understood: split atomic clauses and independently compare against original user messages. Explicit and exclusion requirements need user-source anchors and cannot change disposition. Derived requirements require active parents, acyclic derivation and a necessity rationale. Optional features require a source or parent, and `approved` needs a separate `authorization` anchor in user words; deferred and excluded items have no positive acceptance criteria. Anchors must match the exact declared source span; this does not establish actual consent. Review it manually.

Ambiguities have fields `id`, `question`, `requirement_ids`, `impact` (`blocking` or `reversible`), `options` (at least two `{id,description}`), and `resolution` (`{kind,selected,rationale,anchors}`). Resolution kind is `unresolved` (null selection, empty anchors), `user_confirmed` (selected option and user source anchor), or `assumption` (selected option, empty anchors, allowed only if reversible). A blocking assumption or unresolved blocking ambiguity blocks the baseline. A reversible open question or assumption produces conditional status.

Conflicts have fields `id`, `requirement_ids` (at least two), `description`, `resolution` (`unresolved`, `compatible`, `user_confirmed`), `rationale`, `anchors` (user source anchor only for `user_confirmed`, otherwise empty). Unresolved conflicts block. Confirmed changes to explicit scope require a new brief/baseline, not simply marking conflicting requirements compatible. Actual compatibility is a semantic review.

## Handoff

Object fields: `schema:1`, `baseline` (the complete prior ledger), `baseline_sha256` (digest of that ledger), `mode` (`Light` or `Full`, never Auto), `prompt` (exact final master prompt text), `prompt_sha256` (digest of prompt string), `mappings`, `exclusion_guards`, `disclosed_ambiguities`.

`mappings` contains exactly one row per active requirement: `{ "requirement_id":"R1", "instructions":["exact fragment"], "acceptance":[{"criterion":"Return timezone-aware current time.","fragment":"exact acceptance fragment"}] }`. Every criterion must be mapped once. `exclusion_guards` contains `{requirement_id,fragment}` for each explicit exclusion. `disclosed_ambiguities` contains `{ambiguity_id,fragment}` for every unresolved or assumed ambiguity. Fragments must appear in the exact prompt. Positive mapping of deferred/excluded features blocks. A missing exclusion guard or disclosure blocks. Fragment presence is not proof of correct meaning; the host must check the full prompt for conflicting text, paraphrase accuracy and hidden scope expansion. A later prompt edit requires a new digest and review. Nothing automatically changes the original engine or authorizes execution.
