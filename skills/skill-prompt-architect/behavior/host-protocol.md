# Universal Host Protocol (v5.2.1)

The skill core is harness-, model-, provider- and domain-agnostic. It uses the host's actual available tools, not its brand, and must not depend on a host-specific command, SDK, adapter, installation path or proprietary API. A host adapter is an optional convenience for automated behavioral experiments, not a requirement for prompt generation or behavioral evaluation. A new Agent Skills-compatible host can use the portable contract without adding code to this repository.

## Discover capabilities, not products

For ordinary generation and local skill inventory, use the shared [host-neutral discovery policy](../references/host-discovery.md). The following experiment-specific capability observations do not replace that policy or require an experiment during generation.

For a requested behavioral experiment only, inspect the actual host's exposed tools, documented interfaces and user-confirmed capabilities. Do not probe arbitrary executables, install software, infer support from a brand, or run paid calls to detect capabilities. Record `available`, `unavailable`, or `unknown` for each material capability. Evidence should be a short, non-sensitive observation (e.g. a visible tool or confirmed export capability); an unknown stays unknown. The same host need not perform evaluation and inference.

Optional CLI validation (Python 3.9+, standard library):

```bash
python scripts/behavior.py capabilities observations.json
```

```json
{
  "schema": 1,
  "observations": {
    "skill_loading": {"status": "available", "evidence": "Host exposes a local skill loader"},
    "independent_sessions": {"status": "available", "evidence": "Fresh session operation confirmed"},
    "artifact_export": {"status": "available", "evidence": "Operator confirmed file export"},
    "telemetry": {"status": "unknown"}
  }
}
```

Recognized keys: `skill_discovery`, `skill_loading`, `file_read`, `file_write`, `terminal`, `web_research`, `subagents`, `telemetry`, `independent_sessions`, `model_identification`, `artifact_export`, `trusted_adapter`. The CLI validates declarations and recommends a transport, but does not inspect proprietary host APIs. A recommendation is advisory, not permission to execute. Missing observations become unknown. If there is no Python or terminal in the host, use the manual handoff or a separate authorized evaluator; do not claim automated checks passed unless actually executed. If exact skill loading or fresh sessions cannot be established, results are exploratory/inconclusive, not a controlled release comparison.

## Three transports, one outcome contract

| Transport | How it works | Required integration |
| --- | --- | --- |
| Native | Use the available host tools to open an independent session, load the exact staged release, and write artifacts to the ticket workspace. | None |
| External | Run the trial independently in any host that can load the exact release and export deliverables; import a clean export into the evaluator's prepared workspace. | None |
| Adapter | A trusted optional Python adapter invokes a host automatically. | Only for this transport |

All transports share the same frozen case controls, AB/BA schedule, independent Benchmark Engine acceptance checks, and outcome comparison. Schema 1 adapter manifests and existing reports remain supported. Schema 2 uses `execution` (`native` or `external`) and `trial_kind` (`host` or `synthetic`) instead of `adapter`. No default host path is assumed; choose a relative `skill_path` suitable for the approved workflow, even a neutral staging directory for an external host. In external mode the operator must transfer the exact staged revision to the actual host and independently verify loading, fresh workspace/session, and controls.

## Portable trial lifecycle

1. Freeze the manifest with `plan`. Review the actual controls, exact release trees and independent check commands. Get explicit authorization before host execution, transfer of private inputs, model costs, or acceptance checks. `prepare` only copies clean files; it does not launch a host or execute checks.
2. Run `prepare` to create the next scheduled workspace and ticket. Use the printed `task_file`, `settings_file`, `skill_dir`, `mode` in the ticket, output `prompt` and `artifacts`. Keep the ticket and control files private. Use a fresh, authorized host session, same settings and independently verified exact release. Do not write acceptance commands or control files from generated instructions. No global installs or automatic approval changes.
3. For native mode, write agreed deliverables in the prepared workspace. For external mode, leave the prepared workspace untouched and export only the agreed deliverables, exact master prompt and optional observed telemetry into a clean separate directory. Export modified artifact directories in full, including intentional deletions relative to the fixture. Source files are not deleted by import. No secrets, symlinks, caches, or special files in exports. A new workspace is not a security sandbox; use a disposable least-privilege environment.
4. Save the printed `receipt_template` as a separate JSON file and update it using the actual outcome. Preserve every identity field. Set `session_id` to a unique non-sensitive alias for the independent session, or null when no session was created and the trial failed. `status`: `pass` means the host completed its invocation, not that acceptance passed; `fail`, `timeout`, `unavailable` retain failed attempts. Set `controls_confirmed: true` only if exact skill, requested mode, task/model/inventory/settings and session isolation were confirmed. A successful invocation with unconfirmed controls stops the experiment as control drift. `basis` is `operator-attested` by default; `host-observed` additionally requires `evidence_sha256` from actual host instrumentation retained separately. These are attestations, not proof of host execution. Never fabricate an exit code, duration, token count, or loading trace.
5. Run `collect` with `--execute-trusted-checks` for completed invocations only after authorizing the frozen checks. Failed invocations can be recorded without executing checks. External success requires `--artifacts-dir`. The evaluator runs the independent checks itself, fingerprints prompt and artifacts, rejects changed controls and keeps each attempt. Repeated preparation returns the same outstanding ticket, not a new session or retry. Process one ticket at a time; concurrent calls to the same run are unsupported. Missing earlier records cannot be overwritten by issuing new attempts. Use a new plan/run for changed controls.
6. Repeat in scheduled order until complete, or audit the incomplete run. An observed required regression remains visible even with missing pairs. Review metric coverage and provenance separately. No automatic source edits, release promotion, or memory learning.

The JSON ticket/receipt is portable across transports and future hosts in the sense that it requires no host-specific implementation. A host that cannot load Agent Skills or export exact artifacts is not guaranteed to support a controlled experiment. This is an opt-in evaluation workflow, not an instruction to execute the user's underlying task during ordinary prompt generation.
