# External skill candidate ledger

Run `python scripts/skill_gaps.py ledger.json` from the installed skill directory, or pass `-` for stdin. Input schema 1, existing `mode`, boolean `inventory_complete` (agent attestation), installed exact skill names, gap IDs with `importance` (`required`/`optional`) and neutral fallback IDs, and candidate records. Candidate `review` is `unreviewed`, `reviewed` or `blocked`. Only label reviewed after the workflow's source, auxiliary files, permissions, license and compatibility review. `revision` must be a full lowercase 40-hex commit or null; `path` must be a simple relative `SKILL.md` path or null. Evidence is a line interval in that pinned entry file per claimed gap; `risks` is a list of neutral unresolved risk IDs. No raw bodies or secrets.

```json
{
  "schema":1,"mode":"Full","inventory_complete":true,
  "installed":["python-pro"],
  "gaps":[{"id":"database-optimization","importance":"required","fallback":"manual-query-review"}],
  "candidates":[]
}
```

This example deliberately does not invent an external repository. A candidate object has `repo` (GitHub `owner/repo`), `name`, `revision`, `path`, `review`, `covers` (gap IDs), `evidence` (objects with `gap`, `line_start`, `line_end`), `risks`. Up to 256 gaps/candidates, 2048 installed names, 1 MiB input. The script emits `review_candidate` only with complete declared inventory, no installed-name collision, pinned source, reviewed status, evidence for every covered gap and no declared unresolved risks. `install_argv` is a display-only pinned command suggestion. `gaps_still_uninstalled` lists all gaps regardless of recommendations. `gaps_without_reviewed_candidate` distinguishes unaddressed recommendations from uninstalled ones. Exit 0 for a valid report (including no matches), 2 for invalid input. The script checks structural attestations, not external evidence truth, permissions, security, actual commit existence, installation or host availability. Do not conflate review-ready with trusted or installed. No network or persistent state.
