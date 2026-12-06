# Optional local audit ledger

The checker is a dependency-free Python 3 script shipped with this skill. It checks structural consistency of a declared plan, not truth, relevance, equivalence semantics or generated text. A PASS is not a guarantee of model compliance. Use temporary files outside the user's project; do not expose private paths, secrets or internal deliberation. Manual audit is required even if the checker passes.

Run from the installed skill directory:

```sh
python scripts/audit_plan.py /path/to/temporary-ledger.json
```

On Windows use `py -3` if needed. Exit 0 = consistent declared ledger, 1 = failed checks, 2 = malformed/unreadable input.

## JSON contract

- `profile`: exactly `Minimal`, `Balanced` or `Comprehensive`; `depth`: `lightweight`, `standard` or `deep`; `discovery`: `complete`, `partial` or `unavailable`.
- `task`: `greenfield`, `substantial_redesign`, `existing`, `simple` or `other`; `profile_override`: true only for an explicit user-selected profile; `external_http`: whether outbound HTTP is material; `implementation_step`: integer sequence position for first code change.
- `verified_skills`: array of exact names verified for the target host. No hypothetical names.
- `capabilities`: array with `id`, boolean `required`, `selected` (exact names), `candidates` (see below), `output` (required for architecture/modularity in new software), and `fallback` or `gap` where appropriate. Use IDs from software-engineering.md; for multiple languages/frameworks retain base row and add stack-specific rows. Represent all applicable dimensions; manually record nonapplicable decisions. The script enforces a minimum subset and HTTP-triggered rows, not every possible applicability decision.
- Candidate: `skill`, `status` (`selected`, `provisional`, `equivalent`, `incompatible`, `not_applicable`); selected requires `body_evidence` (section locator and obligation), provisional requires `inspection_required: true`; equivalent requires `retained`, `body_evidence`, `retained_body_evidence`, `obligation_mapping` and `full_equivalence: true` only when actually established. Incompatible/not_applicable require `reason` grounded in the task and skill. A candidate may have different dispositions for different capability rows.
- `activations`: array with `skill`, integer `step`, integer `activity_step` (strictly after load), `activity` (use `design` for architecture/modularity), `directive` (actual prompt directive), `output`. For skills spanning phases use earliest dependent activity; design skills must precede first code change. Manually compare against the final master prompt.
- `requirements`: array with unique `id`, `origin` (`confirmed`, `derived`, `default`), `instruction`, `check`. Include negative requirements and meaningful acceptance checks.

Use the actual inventory and task, not copied example data. Do not turn the user-facing prompt into JSON just to satisfy this optional checker. If no Python/shell is available, perform the equivalent review manually and state the limitation only if material.
