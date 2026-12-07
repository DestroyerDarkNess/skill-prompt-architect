# Critic ledger (schema 1)

`python scripts/critic.py audit ledger.json` (or `-` for stdin). Python 3.9+, standard library only. Exit 0 = review-ready or conditional attestation; 2 = revision required or budget exhausted; 1 = invalid input. JSON size limit 1 MiB; no files written. Hashes use `research.digest(value)`: canonical JSON (sorted keys, ASCII escapes, compact separators, no NaN), SHA-256 over UTF-8, including JSON quotes for a string. This is not the raw-file hash. Hashes bind declared snapshots, not independently authenticated history.

## Top level

| Field | Value |
| --- | --- |
| `schema` | integer `1` |
| `mode` | resolved `Light` or `Full` (not Auto) |
| `baseline`, `baseline_sha256` | complete [requirements baseline](../requirements/ledger.md) and canonical digest |
| `research`, `research_sha256` | complete [research ledger](../research/ledger.md) and digest, or both null |
| `strategy`, `strategy_sha256` | complete [strategy ledger](../strategy/ledger.md) and digest, or both null; requires identical baseline and research |
| `max_rounds` | integer 1–4 |
| `rounds` | nonempty list, at most `max_rounds` |
| `delivery_sha256` | canonical digest of actual final proposal text (must match last reviewed proposal) |

Upstream objects are re-audited at current date, not trusted pass reports. Scope must match. A missing optional upstream is not a pass; reviewer must disclose unknown material facts. A blocked upstream or unselected strategy prevents readiness.

## Round

Required fields: `round` (1-based sequential integer), `previous_sha256` (null for first round, otherwise canonical digest of complete previous round object), `proposal`, `review_method` (`same_agent_separate_pass` or `separate_session`, declared only), `lenses`, `findings`, `responses`.

`proposal` has the five fields `prompt`, `prompt_sha256`, `mappings`, `exclusion_guards`, `disclosed_ambiguities` from the requirements handoff. The CLI reconstructs and validates the handoff with the frozen baseline and mode. Max prompt 300,000 characters subject to overall size limit. The host must independently compare actual delivery text against the digest and re-run original workflow checks.

`lenses`: one object for each ID `problem`, `scope`, `alternatives`, `feasibility`, `architecture`, `failure_modes`, `security`, `verification`. Fields `id`, `status` (`clear`, `findings`, `unknown`, `not_applicable`), `rationale`. `findings` means at least one outstanding finding for that lens; otherwise choose clear/unknown/not_applicable honestly. Essential lenses cannot be not applicable. An unknown lens blocks.

`findings`: newly discovered objections only (max 64 per round), unique IDs across the entire ledger. All fields required:

- `id`, `lens` (above), `severity` (`low`, `moderate`, `high`, `critical`), `basis` (`textual`, `external`, `hypothesis`), `kind` (`defect`, `omission`, `alternative`, `uncertainty`).
- `description`, `impact`, `counterproposal`, `validation`: bounded nonempty text (1,200 characters each).
- `anchor`: `{ "start": 0, "end": 5, "quote": "exact" }` uses Unicode codepoint offsets, end exclusive; must match the exact proposal. Null only for omission with one or more `requirement_ids`.
- `binding`: boolean, true when the objection concerns a binding requirement; requires nonempty `requirement_ids` and always blocks while open. `requirement_ids`: existing baseline IDs (may be empty for structural critique); `claim_ids`: existing research claim IDs (may be empty). Unsupported external objections remain unresolved hypotheses; textual observations are attestations, not proof of correctness.
- `upstream`: `none`, `requirements`, `research`, `strategy`; if a finding requires changing upstream, record the appropriate target. A fix cannot close it in the current frozen ledger; start a new audited case after revising upstream, keeping the old report.

`responses`: exactly one object per **previous** finding, even if already closed; empty for first round. Fields `id`, `disposition` (`open`, `fixed`, `refuted`, `accepted`, `escalate`), `rationale`, `anchor` (exact corrective/contrary span or null), `claim_ids`, `authorization` (list of exact user request/confirmation anchors from frozen brief; empty unless accepted). Responses never mutate original severity or evidence. Fix requires a proposal different from the finding's original proposal and a distinct corrective span; external or hypothesis fixes require currently supported claims. Refutation requires currently supported claims or a distinct contrary textual span for a textual finding. Acceptance requires genuine user authorization, `binding: false`, low/moderate concern outside essential/security/upstream lenses, and supported evidence for non-textual findings. Host verifies actual consent and relevance. Reopen any previously closed finding that recurs. An escalation remains open, not a waiver.

## Output

`review_ready_attestation` means declared mandatory checks and review closure passed; `conditional_attestation` means accepted or open low nonbinding concerns or conditional upstream/handoff; `revision_required` means blockers remain with rounds available; `budget_exhausted` means blockers remain at the limit. Output includes hashes, IDs, round summaries, blockers, and closure states; not raw prompts or finding descriptions. The CLI does not infer semantic findings or execute tests. All attestations require host review. Do not store raw proposals in persistent memory. For runnable examples see `tests/test_critic.py` in the repository.
