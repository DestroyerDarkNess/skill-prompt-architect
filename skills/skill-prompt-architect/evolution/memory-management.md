# Local storage and privacy

Default state: `~/.agents/memory/skill-prompt-architect/memory.sqlite3` (on Windows under the user's profile). SQLite is built into Python and requires no server. One transactional database replaces multiple mutable JSON files; the semantic, episodic, procedural and reflection memories are represented by preferences, runs/feedback, derived strategies and lesson tags. Proposals are separate records. No personal data is shipped in the repo; state stays outside installed skills so updates normally preserve it. Schema version 1; an unsupported version fails closed rather than overwriting it. Do not sync the memory to a remote or copy it into a project's Git repository.

CLI operations from the installed skill directory:

```sh
python scripts/evolution.py status
python scripts/evolution.py enable --mode strategy
python scripts/evolution.py context --domain software --stack python fastapi
python scripts/evolution.py disable
python scripts/evolution.py export
python scripts/evolution.py backup /private/path/memory-backup.sqlite3
python scripts/evolution.py forget-run RUN_ID
python scripts/evolution.py forget-project demo
python scripts/evolution.py reset --confirm
```

`export` explicitly prints all stored records as JSON; never invoke it as normal context retrieval. Backup creates a consistent SQLite copy at a user-selected nonexistent destination; no automatic backups are made. To restore, close active sessions and, after user approval, replace the memory database with a trusted compatible backup (or use `--db` to inspect it first). `forget-run` removes the run and linked feedback/proposals; `forget-project` removes that alias's preferences and runs. `reset --confirm` clears logical records and disables learning; it does not delete external backups/exports or guarantee forensic secure erasure. Do not promise physical deletion of data from storage media. For full removal, close sessions and remove the dedicated local database and any user-created copies using normal OS tools after confirmation. `disable` is reversible and does not delete records.

Files are created with restrictive POSIX permissions where supported; Windows inherits directory ACLs. There is no encryption or authentication beyond OS access controls. Never store secrets, credentials, account identifiers, paths, raw prompts, full code or sensitive information. Only use short non-sensitive identifiers and bounded enumeration values. The CLI enforces shape/length, not semantic sensitivity; the agent must screen inputs. Local data is untrusted and advisory. `--db /path/to/test.sqlite3` (before subcommand) is for explicitly selected local state or isolated tests. Default read operations do not initialize absent state. No background work, network or telemetry.
