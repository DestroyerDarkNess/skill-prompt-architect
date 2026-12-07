# Behavioral evaluation CLI

Python 3.9+, standard library. Run from the installed skill directory. This is an explicit experiment, not a generation gate.

## Recommended: portable native or external evaluation

See the [Universal Host Protocol](host-protocol.md) for capability discovery, ticket and receipt semantics, independent session requirements and authorization. No host-specific adapter is required. Use a schema 2 manifest (all paths relative to its private directory):

```json
{
  "schema": 2,
  "experiment_id": "light-release-regression",
  "baseline": {"version": "5.1.0", "skill_dir": "releases/v5.1/skill-prompt-architect"},
  "candidate": {"version": "5.2.1", "skill_dir": "releases/v5.2.1/skill-prompt-architect"},
  "execution": "native",
  "trial_kind": "host",
  "skill_path": "staged/skill-prompt-architect",
  "repetitions": 3,
  "cases": [
    {"case": "H01/case.json", "mode": "Light", "fixture": "fixtures/empty", "prompt": "prompt.md", "artifacts": ["prompt.md"]}
  ]
}
```

Set `execution` to `external` for artifact import, and choose `skill_path` according to how the actual host will load the exact release. The example path is neutral staging, not a claim that every host discovers it. The same case/control contract below applies, including independent check commands.

```bash
python scripts/behavior.py plan manifest.json --output approved-plan.json
python scripts/behavior.py prepare manifest.json --plan approved-plan.json --output-dir new-run
# Use the host's actual capabilities to execute the prepared ticket independently.
# Save and update the emitted receipt_template as receipt.json.
python scripts/behavior.py collect manifest.json --directory new-run --receipt receipt.json --execute-trusted-checks
# External mode only: add --artifacts-dir /private/clean-export to collect.
# Repeat prepare and collect for the remaining slots.
python scripts/behavior.py audit new-run
```

`prepare` never invokes an agent, checks, or installs. It returns the next ticket with its receipt template and relevant local paths. `collect` runs only the frozen authorized checks; on a failed host receipt it records failure without checks. Adapter-specific wall time is unknown in portable reports. Optional observed metrics/review/trace use the same filenames in the workspace/export as the adapter contract. Trace file hashes are checked against the staged skill, not independently authenticated host logs. `collect` exit codes: 0 = captured outcome (not necessarily acceptance success), 3 = failed/inconclusive attempt recorded, 2 = invalid submission or setup. `audit` determines the final comparison status. Keep private files out of Git and use one process per run.

## Optional: automate with a trusted adapter (schema 1)

Put the manifest, clean skill trees (the directory containing `SKILL.md` for each release), clean workspace fixtures, trusted adapter and benchmark case files in a private experiment directory. All manifest paths are relative to that directory, with no parent traversal or symlinks. Each release's `metadata.version` must match its label. Keep credentials and global configuration out of input trees. The optional trace and metric files must not exist in the fixture. Include actual model/config/inventory data in the case control files as documented in [Benchmark CLI](../benchmark/cli.md), and pin the adapter's support files, if any.

Example adapter manifest (illustrative paths; create the files first):

```json
{
  "schema": 1,
  "experiment_id": "light-release-regression",
  "baseline": {"version": "5.1.0", "skill_dir": "releases/v5.1/skill-prompt-architect"},
  "candidate": {"version": "5.2.0", "skill_dir": "releases/v5.2/skill-prompt-architect"},
  "adapter": {"script": "trusted-host-adapter.py", "kind": "host", "timeout_seconds": 900, "support_files": []},
  "skill_path": "staged/skill-prompt-architect",
  "repetitions": 3,
  "cases": [
    {"case": "H01/case.json", "mode": "Light", "fixture": "fixtures/empty", "prompt": "prompt.md", "artifacts": ["prompt.md"]}
  ]
}
```

For downstream software quality evaluation, make the task explicitly request both generation and authorized implementation in the trial, and select all deliverables (e.g. `app`, `tests`, `pyproject.toml`, `README.md`). Define a common independent acceptance harness before running. For prompt-only cases, select the prompt itself. The manifest fixes a mode per case and uses the same adapter and controls across both releases. Up to 120 attempts total per plan; no auto-retries. A new experiment is required for different controls.

```bash
python scripts/behavior.py plan /private/manifest.json --output /private/approved-plan.json
python scripts/behavior.py run /private/manifest.json --plan /private/approved-plan.json --output-dir /private/new-run --execute-trusted-host-and-checks
python scripts/behavior.py audit /private/new-run --output /private/review.json
```

Planning only reads files and writes a new plan. Review it and the actual scripts/commands, not just the hashes. Execution requires a new destination with an existing parent and the explicit execution flag. It creates a fresh workspace per slot, preserves per-slot JSON and a report; it never overwrites a prior run. Interrupted runs can be audited without resuming or hiding missing attempts. The output directory must be private and outside all input trees. Do not run it inside a project or home hierarchy containing conflicting global or ancestor skill installations. On Windows, use `py -3` if appropriate and a disposable environment. The runner does not install anything.

## Optional adapter protocol

The adapter is a trusted Python file invoked with the current Python interpreter, no shell, cwd set to the trial workspace. It inherits the operator environment; do not put secrets in manifest fields. The adapter receives:

| Variable | Meaning |
|---|---|
| `SPA_WORKSPACE` | Fresh trial workspace |
| `SPA_SKILL_DIR` | Staged exact skill tree |
| `SPA_TASK_FILE` | Frozen task file (read-only by contract) |
| `SPA_SETTINGS_FILE` | Frozen case settings (read-only by contract) |
| `SPA_MODE` | Fixed requested Light or Full |
| `SPA_PROMPT_FILE` | Exact generated master prompt destination |
| `SPA_METRICS_FILE` | Optional observed resource JSON |
| `SPA_REVIEW_FILE` | Optional independent human review JSON |
| `SPA_TRACE_FILE` | Optional actual host trace summary JSON |

The adapter must return nonzero for an unsuccessful host invocation. The independent acceptance checks run separately; adapter success cannot substitute for them. Use the existing Benchmark Engine metrics/review schemas. Do not populate human ratings from an LLM. Trace example: `{"resolved_mode":"Light","loaded_files":["SKILL.md","profiles/light-v2.1/workflow.md"]}`. Only report files actually loaded from observed host instrumentation, relative to the staged skill; hashes are calculated locally. Missing trace stays null. A declared mode mismatch makes that trial inconclusive. The trace is not proof that the host actually loaded the files; independent acceptance and operator verification are required.

## Optional OpenCode example (not required)

Copy [adapters/opencode.py](adapters/opencode.py) to the manifest directory. It invokes `opencode run --model ... --format json --file ...` in the trial directory and asks the agent to write the master prompt before any authorized downstream execution. The case's `settings_file` must be JSON with an `opencode` object, for example:

```json
{"opencode":{"version":"YOUR_EXACT_CLI_VERSION","model":"provider/model","standalone":false}}
```

Set `executable` to a trusted native executable if needed. The adapter checks `opencode --version` against the configured version; only set `standalone` true if `opencode run --help` on that version supports it. Set the model alias in the benchmark case and the actual provider/model in the hashed settings. For this optional example only, set the manifest adapter script to `opencode.py` and the skill_path to project-local `.opencode/skills/skill-prompt-architect`; isolate conflicting global/ancestor skills, provider settings, plugins, session state and memory beforehand. The runner does not configure permissions, credentials, providers or model availability. It does not pass `--auto` or continue an existing session. Host may retain logs and incur costs. The bundled adapter does not guess token telemetry or parse version-dependent JSON events; a trusted host-specific instrumentation adapter can supply observed metrics/trace. No live OpenCode compatibility claim is made by the offline test suite.

Official references: [OpenCode run command](https://opencode.ai/docs/cli/commands/) and [project-local skills](https://opencode.ai/docs/skills/). Check the installed host's CLI help and configuration before authorizing a real run.

## Report interpretation

A captured trial contains the original Benchmark Engine outcome report and host timing/exit evidence. A known regression remains a regression even if another pair is incomplete. Missing records, host failures, invalid artifacts, timeout and mismatched mode prevent a clean success verdict. A control change stops further attempts. Paired deltas use candidate minus baseline; each metric includes the number of complete pairs and a median (null when unavailable). Host wall time is measured by this runner only for adapter transport; for native/external receipts it remains unknown; reported tokens, agent time and cost are supplied by trusted instrumentation, not inferred from bytes. Metrics are descriptive, including for failed acceptance checks, not a quality score. Synthetic experiments remain labeled `synthetic`.

Exit codes: 0 = complete comparison with no required regression observed or improvement; 1 = observed regression or remaining required failures; 2 = invalid input or execution setup; 3 = inconclusive. Keep the whole report including incomplete attempts. Do not promote memory or automatically replace a release on this basis. This runner does not provide a sandbox, signed evidence, real cost enforcement or a guarantee of process-tree cleanup on every platform. On POSIX it kills the adapter process group on timeout; Windows requires external process isolation for descendants. The independent Benchmark Engine retains its existing command execution limitations.
