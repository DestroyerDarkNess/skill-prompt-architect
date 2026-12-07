# Technical knowledge CLI

From the installed skill directory, with Python 3.9+ (standard library only):

```bash
python scripts/knowledge.py status
python scripts/knowledge.py enable
python scripts/knowledge.py add lesson.json
python scripts/knowledge.py confirm LESSON_ID evidence.json --confirm
python scripts/knowledge.py context --domain software --stack python fastapi
```

`add` accepts a file or `-` for stdin. Example **illustrative candidate** (`lesson.json`):

```json
{
  "domain": "software",
  "stack": ["python", "fastapi"],
  "problem": "The first IANA zone listed for a country may not represent its chosen location.",
  "recommendation": "Resolve the timezone of the actual location, and test countries with several zones."
}
```

Optional `project` is a non-sensitive alias explicitly approved by the user. Omitting it makes the lesson domain/stack-scoped. `add` returns a random ID. It does not make the lesson eligible for context retrieval.

Example **illustrative evidence** (`evidence.json`); replace every field with actual observed evidence before confirming:

```json
{
  "kind": "official_documentation",
  "reference": "https://docs.python.org/3/library/zoneinfo.html",
  "observed_on": "2026-12-07",
  "ttl_days": 90
}
```

The example URL is a provenance example, not a claim that this page establishes the whole example lesson. Use a source that actually supports the claim. Evidence kinds: `official_documentation` (public HTTPS URL, no userinfo/query/fragment), `observed_test` or `observed_contract` (SHA-256 of a private evidence artifact, not its content/path). `observed_on` is the actual UTC date; `ttl_days` 1–365 based on stability. Future or already-expired evidence is rejected. Confirmation requires `--confirm` and explicit user authorization, including when refreshing an existing lesson. A same-date confirmation cannot extend expiry. A hash identifies a supplied artifact but does not prove its content, execution or origin. Keep private evidence independently if needed; never commit it by default. The CLI does not fetch URLs or run tests.

```bash
python scripts/knowledge.py export
python scripts/knowledge.py revoke LESSON_ID
python scripts/knowledge.py forget LESSON_ID
python scripts/knowledge.py forget-project PROJECT_ALIAS
python scripts/knowledge.py disable
python scripts/knowledge.py reset --confirm
```

`status` and `context` on a fresh installation do not create files. `context` returns at most 8 relevant, confirmed, unexpired records (override with `--limit`, 1–32), most specific first. Disabled memory returns none. Export remains available for explicit inspection even when disabled. `reset` deletes logical records and disables this store; external copies and forensic traces are not removed. Existing adaptive memory is untouched; use the original `evolution.py` controls for that store. For isolated tests, pass `--db /path/to/test.sqlite3` before the subcommand, never a production database.

Default database: `~/.agents/memory/skill-prompt-architect/knowledge.sqlite3`. SQLite is local and not encrypted by this package. File permissions are best effort; rely on the OS and use a private location. A conservative secret/path pattern check is only a heuristic: it does not guarantee sanitization. Review all paraphrases, identifiers and URLs before storing; use no private sources or credentials. The package does not automatically store command outputs, source code, raw prompts or telemetry. Keep exports out of Git. No network, model training, or automatic source changes.
