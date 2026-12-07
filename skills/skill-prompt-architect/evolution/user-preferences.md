# Preference engine

Persist only explicit durable choices or inferred preferences after the user confirms them. Do not store project-specific requirements as global defaults. Do not seed a profile from examples or presume preferences based on identity. Preferences are structured enumerations defined in the CLI; they are not executable text. Use `set-pref KEY VALUE` with one of `--domain software`, `--language python`, `--project demo`, or no scope for global. Project labels must be non-sensitive user-approved aliases. A preference may be removed with `forget-pref KEY` and the same scope.

Precedence: mandatory host/safety/coverage gates and current explicit instructions > relevant current repository constraints > project preference > language preference > domain preference > global preference > default. Conflicts between multiple language scopes are surfaced as unresolved; do not choose arbitrarily. A current explicit override is temporary unless the user asks to persist it. A saved `planning` preference cannot authorize file changes or waive approvals; a saved `selection_profile` cannot downgrade the required profile default within the chosen mode. Treat architecture preferences as a candidate, not a command to impose complexity.

Examples:

```sh
python scripts/evolution.py set-pref architecture modular --domain software
python scripts/evolution.py set-pref project_configuration pyproject.toml --language python
python scripts/evolution.py set-pref testing comprehensive
python scripts/evolution.py set-pref specificity high
python scripts/evolution.py context --domain software --stack python fastapi --project demo
```

Selection mode is a separate confirmed preference: `set-pref selection_mode Light` or `Full` (global or scoped). It never enables memory automatically. The current explicit Light/Full wins; otherwise the dispatcher uses Auto, with confirmed preferences as routing inputs. Legacy memory context may return Full for compatibility; it is not a confirmed preference or generation default.

Supported keys: selection_mode, architecture, quality, testing, selection_profile, specificity, planning, tooling, dependencies, typing, async_io, project_configuration, response_language. `set-pref --help` lists keys; an invalid value fails without storing it. If a requested preference cannot be represented, apply it in the current prompt, explain that it was not persisted, and propose a schema extension rather than storing arbitrary text. Never include a private profile in the downstream prompt; include only applicable constraints translated into task instructions.
