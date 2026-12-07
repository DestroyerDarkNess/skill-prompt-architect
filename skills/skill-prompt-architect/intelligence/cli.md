# Intelligence CLI

Run from the installed skill directory with Python 3.9+. Replace example roots with the actual installed directories confirmed by the agent. `global`, `project`, and `host` are explicit scope labels, not automatic host detection. A root can be a single skill directory or a directory of immediate skill directories. No recursive search. Multiple `--root` flags are supported. Use `--follow-symlinks` only for trusted, authorized link destinations. The CLI never installs or loads skills.

```bash
python scripts/intelligence.py --help
python scripts/intelligence.py status
python scripts/intelligence.py scan --root 'global=/path/to/global/skills' --root 'project=/path/to/project/skills'
python scripts/intelligence.py enable
python scripts/intelligence.py sync --inventory my-agent-project --root 'global=/path/to/global/skills' --root 'project=/path/to/project/skills'
python scripts/intelligence.py graph --inventory my-agent-project --root 'global=/path/to/global/skills' --root 'project=/path/to/project/skills' --domain software --stack python fastapi
```

`scan` is read-only, even when persistence is disabled, and reports actual files, paths, duplicate names and the complete snapshot fingerprint. Exit 0 means no scan errors; 3 means incomplete scan; 2 means invalid input or another failure. An error does not prove that a host skill is absent. If the declared root set changes, deliberately choose a different inventory alias unless replacing the entire snapshot is intended. An empty complete scan can retire every skill in that alias; review it before authorizing sync.

## Evidence anchors and assessments

Use actual `id` values from `scan`. Read the source file and choose supporting lines (one-based inclusive, at most 100 lines). The anchor digest uses UTF-8 of those decoded lines joined by a newline, with no trailing newline. The whole file digest uses raw bytes. For example:

```bash
python scripts/intelligence.py anchor SKILL_ID 12 18 --root 'global=/path/to/global/skills'
```

The returned object contains `start`, `end` and `sha256`. Use actual observed hashes and IDs; the placeholders below are illustrative and will be rejected if passed unchanged. No raw excerpts are stored.

`profile.json`:

```json
{
  "skill": "ACTUAL_SKILL_ID",
  "context": {"domain": "software", "stack": ["python", "fastapi"]},
  "capabilities": [
    {"tag": "strict-typing", "evidence": {"start": 12, "end": 18, "sha256": "ACTUAL_ANCHOR_HASH"}}
  ]
}
```

`relation.json`:

```json
{
  "a": "ACTUAL_FIRST_SKILL_ID",
  "b": "ACTUAL_SECOND_SKILL_ID",
  "kind": "conflict",
  "context": {"domain": "software", "stack": ["python", "fastapi"]},
  "tag": "type-checker",
  "evidence_a": {"start": 12, "end": 18, "sha256": "ACTUAL_FIRST_ANCHOR_HASH"},
  "evidence_b": {"start": 7, "end": 9, "sha256": "ACTUAL_SECOND_ANCHOR_HASH"}
}
```

After explicit approval, save the assessment using the same complete root set used for sync (shown with a single root for brevity):

```bash
python scripts/intelligence.py profile profile.json --inventory my-agent-project --root 'global=/path/to/global/skills'
python scripts/intelligence.py relate relation.json --inventory my-agent-project --root 'global=/path/to/global/skills'
```

Each operation rescans and checks that the current snapshot matches the saved snapshot. Evidence hashes are recomputed against the current files. The graph returns assessments labeled `agent_attested`, not independent semantic verification. A repeated profile replaces the profile for the same skill and context; a repeated relation replaces the same pair/kind/context/tag. To retract an inventory's assessments and snapshot, use `forget-inventory` and resync only if approved. The CLI does not assign an exclusion score or read/write other memory databases.

## Manage state

```bash
python scripts/intelligence.py export
python scripts/intelligence.py forget-inventory my-agent-project
python scripts/intelligence.py disable
python scripts/intelligence.py reset --confirm
```

Use `--db /private/path/intelligence.sqlite3` before the command to isolate state during testing. The default database lives at `~/.agents/memory/skill-prompt-architect/intelligence.sqlite3`. Store exports privately and never commit them. No raw source, path, free-form notes or secrets should be saved. The database is not encrypted.
