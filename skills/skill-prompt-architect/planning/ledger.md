# Planning ledger (schema 1)

Run from the installed skill directory with Python 3.9+ (standard library):

```bash
python scripts/planning.py plan plan.json
python scripts/planning.py progress progress.json
```

Either command accepts `-` for stdin. JSON input is capped at 1 MiB; duplicate keys and nonfinite numbers are rejected. Exit codes: 0 = valid nonblocked attestation, 1 = malformed/inaccessible ledger, 2 = valid but blocked. Reports omit raw task text and user quotations. All fingerprints use `research.digest(value)` (SHA-256 of canonical JSON, ASCII escaping, sorted keys, compact separators); evidence hashes refer to independently observed evidence bytes using SHA-256, not proof of their content. Do not claim independent verification.

## Plan fields

All fields required; use `null` for absent nullable values. See [requirements ledger](../requirements/ledger.md) for the complete baseline and handoff format; [critic ledger](../critic/ledger.md) for optional final review.

| Field | Value |
| --- | --- |
| `schema` | Integer `1`. |
| `mode` | Resolved `Light` or `Full` (not Auto). |
| `baseline`, `baseline_sha256` | Complete requirements ledger and canonical digest. |
| `handoff` | Complete requirements handoff bound to same baseline and mode, or null for planning-only. |
| `critic`, `critic_sha256` | Complete critic ledger and canonical digest, or both null. Requires a handoff and exact same delivered prompt hash. |
| `tasks` | 1–256 task records with unique IDs. |
| `final_milestone` | ID of terminal milestone; every other node must be its ancestor. |

Task record:

```json
{
  "id": "T1",
  "title": "Implement the time service",
  "kind": "work",
  "rationale": "Required to return current local time.",
  "requirement_ids": ["R1"],
  "depends_on": [],
  "reads": [],
  "writes": ["time-service"],
  "approval_ids": [],
  "completion": "Service returns timezone-aware current time.",
  "acceptance": [],
  "estimate_minutes": null,
  "recovery": {
    "policy": "manual",
    "max_attempts": 1,
    "instructions": "Inspect the failure and replan if necessary."
  },
  "prompt_fragment": null
}
```

- Kinds: `work`, `integration`, `verification`, `approval`, `milestone`. Work/integration/verification require active requirement IDs; approval/milestone cannot declare writes. Integration needs upstream work. Each active requirement needs work or integration. `acceptance` is empty except for verification tasks, where it lists exact `{"requirement_id":"R1","criterion":"Current time"}` records from the baseline. Each criterion needs a verification task downstream of **all** work/integration nodes implementing that requirement.
- `depends_on` lists immediate prerequisites. All references must exist, no duplicate edges, self-dependencies or cycles. `approval_ids` lists required approval nodes, each a transitive prerequisite. Approval nodes use `stop` and cannot declare their own approval IDs. Explicit user intent and host permissions determine actual approval requirements, not this schema.
- `reads`/`writes` list non-sensitive resource aliases (IDs, up to 64 per list). Conflicts occur when at least one task writes a resource that another reads or writes. Unordered conflicting tasks are reported and placed in separate waves; the host must resolve order-sensitive conflicts with explicit dependencies. Aliases cannot prove filesystem/resource isolation.
- `estimate_minutes` is a positive integer for work/integration/verification, nonnegative for approval/milestone, or null when unknown. If any estimate is unknown, the critical path is null. Otherwise report a representative longest dependency path, its estimated length, and all tasks on tied longest paths. This is a precedence-only lower bound under the declared estimates; resource contention, approval wait, calendars and capacity are not modeled.
- `recovery.policy` is `stop`, `manual`, or `retry`; stop/manual allow one attempt, retry allows 2–5. All have nonempty recovery instructions. Retry is a suggestion only, not execution authority.
- `prompt_fragment` is null for planning-only; otherwise must occur exactly in the handoff prompt. The host must verify its semantic correspondence and all final prompt audits. No fragment match alone proves coverage.

Plan reports `plan_ready_attestation`, `conditional_attestation` (upstream conditional), or `blocked`. Missing work, missing criteria, premature verification or upstream blocked reviews prevent readiness. Structural errors (invalid references, malformed data, cyclic graph, mismatched hashes) are invalid inputs, not ready plans.

## Progress replay

`{"schema":1,"plan":<complete plan>,"plan_sha256":<canonical digest>,"authorization_sources":[],"events":[]}`. `authorization_sources` uses records `{"id":"U1","kind":"confirmation","text":"Approve integration."}`. Every event is:

```json
{
  "task_id": "T1",
  "action": "start",
  "evidence_sha256": null,
  "authorization": [],
  "rationale": "Authorized execution was started."
}
```

Actions are `start`, `retry`, `pass`, `fail`, `approve`, `deny`. Replay in chronological order (maximum 2048 events): start requires pending state, passed prerequisites, and no conflict with currently running tasks. Retry requires prior failure and remaining retry budget, with the same prerequisite/resource checks. Pass/fail require running state and a lowercase 64-character SHA-256 evidence fingerprint. Approval/denial require a pending approval task, passed prerequisites and at least one exact Unicode codepoint span from a real confirmation source (`source_id`, `start`, `end`, `quote`); a span cannot be reused for another gate. No other action accepts authorization spans or evidence hashes. The host independently verifies actual consent, provenance, evidence and authorization to run. Denial and exhausted/manual/stop failures block descendants; no automatic rollback or retry. A successful task cannot be replayed as pending without an explicit new plan. Preserve historical ledgers privately if authorized; hashes do not make a user-editable ledger tamper-proof.

The report lists states, attempts, individually ready tasks, retryable tasks, awaiting approvals, running tasks and terminally blocked tasks/descendants. `completed_attestation` requires the final milestone to pass after its prerequisites. `in_progress` includes pending approvals or retryable failures. A blocked plan cannot advance. A conditional plan remains conditional; the host must resolve material assumptions and authorization before executing. Never interpret report status as proof of real completion or permission to run work.
