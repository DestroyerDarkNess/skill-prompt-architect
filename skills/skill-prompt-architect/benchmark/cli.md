# Benchmark CLI

Python 3.9+ standard library. From the installed skill directory, use `python scripts/benchmark.py --help` (Windows: `py -3`). It writes JSON to stdout; `--output` optionally creates a new private file, never overwriting evidence. No persistent state or network service is created. Keep reports, prompts, control files and experiment artifacts outside Git and the skill directory. Reports retain hashes, labels, byte/file counts, exit codes, durations and optional ratings/metrics, not raw code, prompts, commands or output. Hashes are not encryption or proof of provenance; do not put secrets into labels, control files, or reports.

## Case manifest

Paths are relative to the manifest directory, without parent traversal or symlinks. Prepare `task.txt`, `inventory.json` (skill content/version digests), `context.json` (initial repo snapshot, approved preferences, constraints, available tools), `settings.json` (model revision, generation settings and seed policy), and optionally independent harness files. Example:

```json
{
  "case_id": "country-api",
  "task_file": "task.txt",
  "inventory_file": "inventory.json",
  "context_file": "context.json",
  "settings_file": "settings.json",
  "agent": "confirmed-host-alias",
  "model": "model-revision",
  "environment": "windows-python312-frozen",
  "harness_files": ["acceptance.py"],
  "checks": [
    {"id": "acceptance", "argv": ["python", "C:/private/benchmark/acceptance.py"], "timeout_seconds": 60, "required": true},
    {"id": "lint", "argv": ["uv", "run", "ruff", "check", "."], "timeout_seconds": 60, "required": false}
  ]
}
```

This is an illustrative manifest, not a bundled FastAPI acceptance suite. Use the actual absolute path to the frozen independent harness in `argv`. Include every external harness file and fixture in `harness_files` (relative to the manifest); an empty list is allowed for installed tools. The runner hashes the controls and harness file contents, and captures the local OS/release/machine/Python version. The operator must ensure the commands really use those harness files, the declared model/settings/inventory correspond to the runs, the initial workspaces are equivalent, and the installed tool versions match. Equal hashes alone cannot establish that. A case can have 1–64 unique checks, at least one required. A check is an argv list, no shell expansion; exit zero means pass, nonzero means fail, timeout/unavailable is unknown. A check should return nonzero only for the failure it is designed to measure. On Windows use actual executable names; avoid `.bat`/`.cmd` or shell wrappers for untrusted inputs. Commands inherit the local environment and can change files or access the network. Use only trusted commands in a separate sandbox where needed; no automatic install or model inference is provided.

## Capture and compare

The following commands are illustrative; substitute real paths and select all deliverables. Run the two variants independently first. For each pair, run the same case against both projects, with the same baseline and candidate labels across repetitions.

```bash
python scripts/benchmark.py capture --case /private/case.json --workspace /work/light --prompt /private/light.txt --variant baseline --version 3.3.0 --mode Light --pair trial-1 --artifact app --artifact tests --artifact pyproject.toml --artifact README.md --execute-trusted-checks --output /private/light-1.json
python scripts/benchmark.py capture --case /private/case.json --workspace /work/full --prompt /private/full.txt --variant candidate --version 3.4.0 --mode Full --pair trial-1 --artifact src --artifact tests --artifact pyproject.toml --artifact README.md --execute-trusted-checks --output /private/full-1.json
python scripts/benchmark.py compare --baseline /private/light-1.json --candidate /private/full-1.json --output /private/comparison.json
```

For a mode-only experiment use the same version for both. For a release-regression experiment use the same mode for both. Changing both confounds attribution. Multiple reports: `compare --baseline b1.json b2.json --candidate c1.json c2.json`. Pair IDs must match, run IDs must be unique, and all control fingerprints must match. Capture without `--execute-trusted-checks` records `not-run` and does not execute anything. A capture report may contain failed checks; its exit code reports successful collection, not passing tests. Artifact snapshots exclude common cache/dependency directories and are bounded to 20,000 files and 256 MiB. Do not select the whole workspace indiscriminately; `--artifact` is repeatable and can refer to individual files. Source paths and hashes are folded into a manifest digest. Changes to selected artifacts, prompt, controls or harness during capture make the comparison inconclusive; this is not a filesystem sandbox or a defense against malicious code that restores files before exit.

Optional `--review review.json` accepts only integer ratings 1–5 for `maintainability`, `scope_fit`, `readability`, `user_satisfaction`, `security_review`. `--metrics metrics.json` accepts nonnegative `input_tokens`, `output_tokens` (integers), `agent_seconds`, `cost_usd`. These are explicitly operator-reported, not runner-measured; omit unavailable fields. The runner records check wall time separately. Use the same rubric and resource measurement method for both variants. No weighted winner score is calculated.

Comparison exit codes: 0 = improvement or no observed required regression (all candidate required checks pass); 1 = regression or remaining required failures; 3 = inconclusive; 2 = invalid input/output. Any observed required pass→fail dominates other pairs; both failures are not a successful result. Optional check transitions are reported but do not decide the required gate. Timeout, unavailable and not-run never count as passes. A changed snapshot is inconclusive. Output includes each pair, check transitions, artifact and prompt size deltas, and separate human and resource observations. Reports are local, editable JSON, not signed attestations. This system measures tested behavior, not universal code quality.
