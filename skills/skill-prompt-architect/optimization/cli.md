# Optimization CLI contract

Python 3.9+, standard library. Run from the installed skill directory. All inputs are private, trusted, user-authorized files. Outputs are JSON on stdout and optionally exclusively created at a new path (`--output`). No persistent store, provider calls, subprocess execution or source mutations. Invalid inputs exit 2; successful evaluation (including retain-baseline) exits 0. Check the returned status, not just exit code.

## Freeze

`python scripts/optimize.py freeze --manifest /private/manifest.json --output /private/plan.json`

Manifest example (paths relative to manifest directory; no symlinks or parent traversal):

```json
{
  "mode": "Light",
  "baseline": {"id": "original", "prompt_file": "original.txt", "reviewed": true},
  "variants": [{"id": "candidate-a", "prompt_file": "candidate-a.txt", "reviewed": true}],
  "development_case": "dev-case.json",
  "holdout_case": "holdout-case.json",
  "development_pairs": ["dev-1", "dev-2", "dev-3"],
  "holdout_pairs": ["hold-1", "hold-2", "hold-3"],
  "objective": "required-correctness"
}
```

Both cases use the [benchmark contract](../benchmark/cli.md), matching all controls except harness/check hashes. Use distinct independent harnesses and check specifications, same case ID, and freeze both before generating or testing candidates. The plan contains hashes rather than raw prompt text. A digest detects accidental drift, not deliberate fabrication. Keep the original plan; do not regenerate it after seeing evidence.

Objectives: `required-correctness` (required-check improvements, no regression); or `input_tokens`, `output_tokens`, `agent_seconds`, `cost_usd` (operator-reported metrics, functionally passing baseline and candidate, minimum gain in every matched pair; optional `min_improvement_percent` integer 1–100, default 10). The percentage is an experimental objective, not a universal quality threshold. Missing measurements or zero baseline make resource comparison ineligible. No file-count or prompt-length proxy. Human assessments remain separate; scope/quality review is mandatory before attesting `reviewed`.

## Development selection

Execute independently using the existing authorized benchmark workflow. Each report must use its variant ID, same actual mode, exact prompt, case and planned pair. Save every capture. Group manifest example:

```json
{
  "original": ["runs/original-dev-1.json", "runs/original-dev-2.json", "runs/original-dev-3.json"],
  "candidate-a": ["runs/a-dev-1.json", "runs/a-dev-2.json", "runs/a-dev-3.json"]
}
```

`python scripts/optimize.py select --plan /private/plan.json --development /private/development.json --output /private/selection.json`

A unique best eligible candidate yields `candidate-selected-for-holdout`; a tie or no improvement yields `retain-baseline`. The score is either the count of improved required checks over the frozen pairs or the worst paired percent resource gain. Do not compare scores across different objectives/cases.

## Independent confirmation

Only the baseline and selected candidate are evaluated on the holdout split. The holdout group manifest has the same shape but contains fresh holdout reports. Do not reveal or use the held-out outcomes during development selection. The confirmation CLI recomputes the selection from the original evidence and rejects mismatches or reused run IDs.

`python scripts/optimize.py confirm --plan /private/plan.json --development /private/development.json --selection /private/selection.json --holdout /private/holdout.json --output /private/confirmation.json`

`recommend-for-user-review` means the selected candidate meets the declared objective on both splits, not that it is safe to adopt automatically. `retain-baseline` means no confirmation. No alternative may be selected using held-out outcomes. Review the actual prompt and downstream outputs independently before any authorized adoption. See [workflow](workflow.md).
