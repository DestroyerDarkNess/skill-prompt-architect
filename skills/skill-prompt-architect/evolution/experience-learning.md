# Episodic learning

After an audited master prompt, create a minimal run record using `register -` (stdin) or a JSON file outside the user's project; do not retain temporary files. JSON input:

```json
{"domain":"software","stack":["python","fastapi"],"profile":"Comprehensive","selection_mode":"Full","skills":["python-pro","fastapi-expert"],"techniques":["zero-shot","prompt-chaining"]}
```

The names above are illustrative, not a valid discovered inventory or a complete coverage plan. Replace them with the exact final verified selection. Record actual `selection_mode`; legacy input without it defaults to Full for compatibility. Optional `project` is an explicitly chosen alias. The CLI validates structure, not whether names really exist; the architect must do that before recording. `register` returns a UUID run ID and pending status. Run IDs are local identifiers, not evidence of execution. Do not register multiple runs for the same prompt merely to accumulate votes.

After the downstream execution, record feedback only when authorized and the run is identified. Use `feedback -` or a temporary JSON file. For a user's qualitative report that the code was exceptional:

```json
{"run_id":"REPLACE_WITH_RUN_ID","rating":"positive","evidence":"user_reported","lessons":["excellent-quality"]}
```

For an actually observed passing test and smoke check, with authorization, use `evidence: observed` and `checks: ["tests", "smoke"]`. A report quoted by a user or another agent is user-reported unless the recording agent can actually inspect the evidence. Do not classify a failed verification as positive observed evidence. One feedback record per run prevents duplicate votes; a correction may remove the mistaken run and register a corrected record only with authorization. Unknown or pending outcomes never count as success. Never persist source, prompts, command output or credentials.
