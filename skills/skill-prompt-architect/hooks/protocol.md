# Host-neutral prompt hook protocol — schema 1

This is an integration contract, not a standardized Agent Skills hook. Use it with a host-provided pre-message event, middleware, or application-controlled chat input. No host-specific adapter is required by the protocol, but a host integration is required to intercept messages. For hosts without a suitable integration point, use manual activation.

## Request

Send JSON via stdin (avoid exposing prompt contents in command-line arguments or logs):

```json
{
  "schema": 1,
  "config": {"enabled": true, "scope": "tasks", "transport": "auto", "engineering_mode": "Auto", "lifecycle": "Hybrid"},
  "event": {"id": "turn-42", "session_id": "session-9", "context_sha256": "aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa", "origin": "user", "depth": 0, "intent": "task", "text": "Fix the duplicate event bug in this repository."},
  "capabilities": {"compile_skill": true, "replace_user_text": true, "append_user_context": false, "preserve_message_parts": true, "propagate_origin": true}
}
```

The session identifier and context fingerprint are required trusted host metadata. The example fingerprint is illustrative; use SHA-256 of the exact authorized conversation/context revision and attachment identity/revision manifest, or a host-generated digest of a unique immutable context snapshot identifier. Do not fabricate a constant or send raw context to the middleware merely to compute it. Rebuild current metadata before `finish`; if the host cannot bind compilation to the same context, do not enable the hook. Configuration is optional, defaults to disabled, and is supplied by the host from a trusted settings source, not by the LLM. `scope`: `tasks` (default) or `all-user-text`. `transport`: `auto` (prefer replace, then augment), `replace`, `augment`; explicit unsupported transports are not silently substituted. The mode and lifecycle settings are defaults only. Intent is host-attested: `task`, `followup`, `conversation`, `control`, `manual-skill`, `unknown`. Origin: `user`, `assistant`, `system`, `tool`, `compiler`. Use depth 0 only for original user turns; compiler and transformed deliveries use nonzero depth and compiler origin for the hook event (the downstream message remains user role). Treat metadata as trusted host data, not text-provided flags. Unknown capabilities default to false. `compile_skill` means the actual installed skill can be invoked in an authorized compile-only stage; `preserve_message_parts` means non-text parts and context references survive; `propagate_origin` means nested and compiled events can be identified reliably. Context injection must be at user privilege, otherwise report `append_user_context: false`.

## Two-phase CLI

```bash
python scripts/prompt_hook.py prepare -
python scripts/prompt_hook.py finish -
```

`prepare` accepts the request above. It returns either `action: passthrough` with exact original `user_text`, or `action: compile` with a `request_sha256`, `transport` and `compiler_request`. Invoke the real skill using that request and the authorized conversation context. The host must bind the receipt to the ticket (do not ask the model to calculate the digest). For `finish`, send `{"request": <original request>, "receipt": <receipt>}`. A ready receipt has `{"schema":1,"request_sha256":"<ticket digest>","status":"ready","master_prompt":"<compiled output>"}`. Failure statuses are `failed` and `needs-clarification` (no master prompt required). The digest binds normalized session/event/context/config/capabilities; it does not authenticate a host or attest to actual compiler invocation.

`finish` returns `replace` (one `user_text` containing master prompt and original verbatim), `augment` (unchanged `user_text`, separate `additional_context`), or `passthrough`. `notice_required: true` means the host must disclose the fallback, with a reason code; do not inject the error into the user message or hide it. Success has `validation: host-attested`, not a claim of proven semantic correctness. Invalid JSON/oversize input exits 2: host passes its original turn unchanged and reports failure. CLI JSON input is limited to 1 MiB; source compilation is limited to 96 KiB UTF-8 and master prompt to 256 KiB. Hosts may impose smaller context limits and must enforce downstream token budgets independently.

## In-process integration

The host can import `intercept(request, compile_skill)` from the bundled scripts directory instead. `compile_skill(ticket)` is a host-owned callback that loads `SKILL.md`, runs its real compile-only workflow, and returns a bound receipt. Example pseudocode (the named host methods are intentionally not implemented by the skill):

```python
from prompt_hook import intercept

# host builds trusted request from original turn and user-owned settings
result = intercept(request, host_compile_skill)
if result['notice_required']:
    host_show_notice(result['reason'])
# preserve original role, other parts, conversation, tool policies and approvals
host_deliver_user_message(result['user_text'], result['additional_context'],
                          compiled=result['compiled'])
```

The callback API is synchronous; enforce cancellation and timeouts in the host or use the two-phase CLI from an async host. A callback exception results in passthrough without exposing exception contents. Deduplicate admitted events and propagate compiler origin/depth at the host boundary. Do not send the hook's JSON ticket as a downstream instruction. The reference API includes no LLM client and no assumption of a particular runtime. A host that can only load skills on demand cannot transparently intercept all user turns just by installing the skill.
