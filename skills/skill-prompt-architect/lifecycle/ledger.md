# Lifecycle CLI and ledger

Python 3.9+, standard library. From the installed skill root:

```bash
python scripts/lifecycle.py plan request.json
python scripts/lifecycle.py audit delivery.json
```

Both accept `-` for stdin, return JSON, exit 0 for planned/conditional/ready, 2 for blocked and 1 for invalid. Input is bounded to 1 MiB. No filesystem inspection, network, command execution, or persistent storage is performed by the CLI. The host supplies evidence summaries, not secret data or absolute paths.

## Request (schema 1)

```json
{
  "schema": 1,
  "scope": "webhook-service",
  "requested": null,
  "state": "existing",
  "change": "evolve",
  "inspection": "observed",
  "basis": "Inspected existing API routes, store and regression tests; requested bug fix."
}
```

`requested`: null (Hybrid default), `Greenfield`, `Brownfield`, `Hybrid`. `state`: `new`, `existing`, `unknown`, `not_applicable`. Scope refers to the actual target of the change, not the entire workspace. `change`: `build` (independent new project), `evolve` (existing component, including ordinary features), `extend` (new material subsystem integrated with existing software), `unknown`, `not_applicable`. Both state and change must be `not_applicable` for a non-project task; no explicit policy can be skipped. `inspection`: `observed` (host actually inspected relevant evidence), `supplied` (user supplied facts not independently verified), `unavailable` (insufficient access). Known project state requires observed or supplied evidence. `basis` is a short bounded host declaration. State/change contradictions block. Explicit Greenfield cannot silently replace an existing scope; explicit Brownfield must not create a separate new subsystem. Unknown facts require conditional inspection-first instructions. Policy and effective branch are separate fields; Hybrid may resolve Greenfield, Brownfield, Hybrid or Unresolved. For supplied existing facts, verify baseline before edits.

## Delivery audit (schema 1)

Use exactly `schema`, `request` (original request), `plan_sha256` (`research.digest(plan(request))`), `prompt` (actual final text), `mappings` (one `{ "id": "<obligation from plan>", "fragment": "<exact final prompt fragment>" }` for each obligation), and `review` (null or `{ "status": "pass", "prompt_sha256": "<research.digest(prompt)>", "summary": "<actual host review>" }`). A failing or missing review blocks. The host must evaluate whether each fragment meaningfully implements the obligation; substring matching alone does not establish semantic coverage. The result binds the prompt and scope and reports blockers and conditional advisories. It is not proof that a repository was inspected, a migration was safe, or the downstream code is correct.

In orchestration schema 2, include this exact request under `request.lifecycle` and this delivery under `ledgers.lifecycle` when the plan selects a lifecycle stage. The orchestration auditor verifies the scope and exact final text and reruns the validator. Historical schema 1 orchestration documents retain their previous contract for replay only. New generation must use schema 2 (including `not_applicable` where appropriate). Direct generation can use this standalone audit. See [workflow.md](workflow.md).
