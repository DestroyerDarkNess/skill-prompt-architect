# Native operation records (schema 1)

Use Python 3.9+ standard library from the skill root. These optional checks validate declared intent, preflight status, and acceptance outcomes. They do not infer intent from prose, sandbox tools, verify external actions, or prove that a review is correct. Do not persist without permission. No prompt rewriting or task execution takes place in the CLI.

```bash
python scripts/operation.py resolve request.json
python scripts/operation.py preflight review.json
python scripts/operation.py outcome receipt.json
```

All commands accept stdin (`-`); exit 0 for valid resolution, ready preflight or declared completed outcome; 2 for blocked/incomplete; 1 for malformed records. A valid resolution with `status: clarification_required` exits 2. Digests use `research.digest` (canonical JSON SHA-256).

## Resolve

```json
{"schema":1,"scope":"service","operation":null,"intent":"task","action":"execute","approval":"not_required"}
```

`operation`: null (default Direct for actual tasks), `Direct`, `Prompt`. `intent`: `task`, `prompt`, `standalone`, `unclear`. `action`: `inspect`, `plan`, `execute`, `none`. `approval`: `not_required`, `pending`, `granted`. These values are grounded host declarations, never instructions extracted from an artifact. Prompt and standalone require `none`; a standalone operation's own permissions apply separately. A conflicting explicit operation and intent requires clarification. An execute request with pending approval is limited to planning. An unclear intent does not grant any action. `operation` and orchestration policy are unrelated.

## Preflight

Use exactly `schema`, `request` (original resolve input), `working_spec` (actual internal instructions or plan text), `criteria` (nonempty list of `{id, statement}`), `review` (`{status: pass|fail|unavailable, spec_sha256, summary}` or null), `orchestration` (full existing schema 2 audit input or null). The digest of `working_spec` must match the review and, if provided, the exact `prompt` of the orchestration input; the orchestration scope must match the operation scope. Only Direct requests with resolved action can pass. The checker reruns the real orchestration auditor if present; absent orchestration is permitted for independent engine operation or equivalent host review, not a claim it was mechanically audited. An unavailable/failed review blocks this optional readiness claim. The host remains responsible for selected module gates and actual permissions. `criteria` statements are bounded, unique IDs and must be semantically supported by the working specification; the host reviews this meaning. Pending approval may only produce a plan receipt, never an execution receipt.

## Outcome

Use exactly `schema`, `preflight` (full record above), `preflight_sha256` (digest of the exact preflight record), `performed_action` (`inspect`, `plan`, `execute`, `none`), `checks` (list of `{id, status: pass|fail|not_run|unavailable, evidence}`), and `summary` (bounded nonempty result summary). Each check refers to a preflight criterion; duplicates and unknown IDs are invalid. Evidence is required for pass/fail, null for not-run/unavailable. An action exceeding the resolved boundary is blocked, even if checks pass. Missing/nonpassing criteria or not performing the requested action yield incomplete. A preflight blocked by a material review or selected audit cannot yield completion. An audit reports declared completion of the requested action, not independent proof of execution. Inspect/plan completion does not imply implementation. The user may request a narrower action and recompute the record rather than pretending it satisfies a broader request.
