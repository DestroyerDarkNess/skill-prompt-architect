# Adaptive evolution lifecycle

The adaptive layer is optional and local. It does not train the model or automatically edit its instructions. It preserves the core capability and prompt-engineering gates. All commands use the installed skill's `scripts/evolution.py` path resolved by the host. Examples use `python`; use `py -3` on Windows if necessary. Python 3.9+ standard library only.

## Modes and authorization

- `off` (initial default): no collection or contextual retrieval, no file creation by status/context. The selected stateless Light or Full workflow remains available.
- `memory`: explicitly confirmed preferences, minimal run metadata, feedback and reflection retrieval.
- `strategy` (recommended when explicitly enabled): memory plus evidence-gated strategy recommendations computed from matching experience.
- `proposal`: strategy plus recording source-improvement proposals for review. Never self-apply a patch, run an updater, install skills, or change the hard gates. User approval of a proposed direction is not approval of a specific diff.

`enable --mode strategy` is opt-in to storing minimal run metadata for future uses; confirm that the user wants persistent local learning. `disable` stops retrieval/collection but retains existing data until the user requests deletion. Never silently enable on install. Feedback about a one-off task may be used in the current conversation without storing it. Only record explicit user feedback or actually observed validation evidence for an unambiguously identified run. Do not fabricate evidence or treat an agent's self-rating as verification.

## Workflow

1. Read status. If active, normalize domain (e.g. `software`, `research`, `creative`), stack tokens (e.g. `python fastapi`) and optional non-sensitive project alias (not a path). Retrieve scoped context; pass `--selection-mode Light` or `Full` for an explicit current mode, otherwise use the returned resolved selection mode. The CLI filters experiences by mode; legacy runs are Full. See [preferences](user-preferences.md) and [storage](memory-management.md).
2. Preserve explicit current requirements and hard gates. Apply relevant preferences and optionally evidence-backed strategy candidates. Re-run the normal inventory discovery and selection audit. See [adaptive prompting](adaptive-prompting.md).
3. After final audit, register a run with the exact selected skill names, one profile, actual `selection_mode` (Light or Full) and actual selected technique IDs, not the prompt itself. Do not register hypothetical alternatives or claim activation. The returned ID is a feedback handle; do not add it to the downstream task requirements.
4. When feedback arrives, link it by ID (ask if ambiguous), distinguish user-reported and observed evidence, and record only bounded structured fields. See [experience learning](experience-learning.md) and [feedback evaluation](feedback-evaluation.md).
5. In strategy mode, retrieve the derived candidates next time; no separate optimization command is needed. See [strategy optimization](strategy-optimization.md). In proposal mode, a recorded negative lesson or repeated limitation can justify a proposal, but no source change occurs automatically.

## Proposal workflow

Use `propose RUN_ID selection` (other kinds: `prompt-template`, `evaluation`, `memory-policy`) to register a pending proposal linked to feedback. In a separate review, explain the issue, evidence, affected files, exact proposed change, regression tests and rollback. If the user requests a patch, work in a separate copy or branch; preserve original instructions, run structural and behavioral tests where available, show the diff, and request explicit approval of that diff before applying to the maintained repository. `resolve-proposal ID approved-for-review` records approval of the direction only; `rejected` closes it without change. The CLI never writes source or applies patches. Never weaken shared architecture, mode-specific specialist, provenance, approval, privacy or verification gates. A failed check blocks promotion; use existing version control for source rollback.

If CLI execution, storage or permissions fail, continue without memory and report the limitation when relevant. No background scheduler, network, model calls or external storage are part of this module.

The v3.3 restored Light workflow tags newly registered Light runs as `light-v2.1` in existing context JSON. Old Light runs remain stored/exportable but are excluded from restored Light strategy and reflection retrieval; Full behavior and confirmed preferences are unchanged. No schema migration is needed.
