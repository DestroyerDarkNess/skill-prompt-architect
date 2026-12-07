# Optional host hook installer — v5.5.4

Install the skill through the host's normal Agent Skills installation mechanism first. The installer below registers an optional adapter only; it does not install the skill or a model. Python 3.9+ is required. Host versions must implement the documented hook event; installation by itself is not evidence of runtime support.

## Choose an integration

| Host | Registered event | Automatic same-turn activation | Separate pre-LLM compile |
| --- | --- | --- | --- |
| Codex | `UserPromptSubmit` | Static developer-context activation instruction | Not provided by this adapter |
| Claude Code | `UserPromptSubmit` | Static context activation instruction | Not provided by this adapter |
| Gemini CLI | `BeforeAgent` | Static additional-context activation instruction | Not provided by this adapter |
| OpenCode 1.x | `chat.message` | Appends a static instruction to a single text-only user part | Not provided by this adapter |
| OpenCode 2.x | session `prompt` | Appends a static instruction to plain text at admission | Not provided by this adapter |
| Application/custom harness | [strict protocol](protocol.md) and compiler bridge | Host-selected | Yes, if its own compiler and context snapshot contract are satisfied |

The installed adapters intentionally use **same-turn activation**: the current agent reads the actual skill, prepares an internal master prompt and continues the original authorized task without user copy/paste. They do not generate a master prompt in Python, call a second LLM, or claim that the first LLM request contains a separately compiled master prompt. They rely on the agent honoring the activation instruction and accessing the skill. The instruction is static except for trusted enum configuration; user text and compiled text are never inserted at developer/system privilege. The strict protocol remains a separate path for hosts that can provide an actual compiler and correct user-level delivery.

### One-step installation on Windows

From any interactive PowerShell terminal, use the single remote command after this release is published to `main`:

```powershell
& ([scriptblock]::Create((irm 'https://raw.githubusercontent.com/DestroyerDarkNess/skill-prompt-architect/main/install.ps1')))
```

Review the script in the repository before executing remote code. The script calls `npx skills@latest add` with global scope and the native interactive agent menu intact. Then a separate hook menu lets you choose one or several hosts, enable or register them disabled, or skip hook setup without changing existing hooks. If the native installation was cancelled, select `0`. Only select hooks for hosts where the skill was installed. No manual cloning or directory changes are required. Python 3.9+ is checked only for hook installation.

For a trusted extracted release, run `.\install.ps1` from the repository root. Optional `-Harness codex,opencode-v1` bypasses the hook selection menu, but not the native Skills CLI menu. Accepted identifiers: `codex`, `claude-code`, `gemini-cli`, `opencode`, `opencode-v1`, `opencode-v2`. The script uses its local repository when available, otherwise the remote GitHub repository; `-Source` overrides it. `-Disabled` registers hooks without enabling them, and `-SkillRoot` overrides the installed path. The installer checks the installed skill version, preserves conflicting OpenCode registrations, and reports local verification separately from live execution. It does not change trust or execution policy. Existing registrations retain their runtime; to refresh an adapter, use the explicit uninstall/reinstall procedure below.

### Manual installation on Windows, macOS or Linux

Extract the release to a trusted directory. From the repository root:

```powershell
npx skills@latest add . --skill skill-prompt-architect -g -y
cd "$HOME\.agents\skills\skill-prompt-architect"
python scripts/install_hook.py install --host codex --enable
```

The Windows `cd` above targets the default global skill location; use the actual path printed by the skill installer if different. Alternatively, from the extracted repository root use `cd skills/skill-prompt-architect`. On Unix use `cd "$HOME/.agents/skills/skill-prompt-architect"` for the default global path. The command above is a Codex example; replace `codex` with the identifier of your actual host. Codex Desktop uses `--host codex`, not OpenCode. For the first automatic OpenCode installation, `opencode` detects the major from `opencode --version`; if the executable is unavailable or its major cannot be verified, explicitly choose `opencode-v1` or `opencode-v2` after checking your installation. Desktop users do not need to install the CLI solely for this. `status --host opencode` is read-only and reports an uninstalled state without invoking the CLI. Once installed, the alias resolves the owned registration for all management operations without invoking the CLI. `doctor`, `enable`, `disable` and `configure` require installation first; uninstall before installation is a no-op. Do not install both OpenCode adapters. Install without `--enable` to leave the hook off. These commands do not require additional API keys. On Unix, use `python3` if `python` is unavailable.

Close running hosts before registration/uninstallation; do not concurrently edit their config files. Restart the host, use its normal hook trust/approval workflow, and ensure the installed skill is actually discoverable. This installer never changes trust settings, host feature flags, sandbox or permission settings, or skips approval. Codex may require hook review/trust; Gemini CLI must have hooks enabled; inspect the respective client's configuration UI/documentation. No automatic system-wide modifications or automatic downloads are made.

### Control

```powershell
python scripts/install_hook.py status --host codex
python scripts/install_hook.py doctor --host codex
python scripts/install_hook.py disable --host codex
python scripts/install_hook.py enable --host codex
python scripts/install_hook.py configure --host codex --engineering-mode Light --lifecycle Brownfield --scope tasks
python scripts/install_hook.py uninstall --host codex
```

Replace `codex` with any supported host. Defaults: disabled, tasks, Auto, Hybrid. `tasks` asks the current agent to classify substantive tasks; the Python adapter does not classify semantic intent. `all-user-text` also requests activation on follow-ups with proportional behavior. Slash commands, explicit skill references, blank/oversized text, marked internal calls, and already-appended markers bypass conservatively. This is not an exact-once gate for every proprietary host or retry. The OpenCode adapters skip attachments, selected skills/agents, and multipart input they cannot safely modify. The original text is retained verbatim as a prefix on supported plain-text OpenCode turns. On failure, the original request continues.

`status` verifies only the registered file and owned settings; it does not claim the host has loaded or trusted it. `doctor` runs a local subprocess with a synthetic input and checks the output, not a real LLM. To verify the actual integration, restart your host and submit a harmless new task such as `Inspect this repository read-only and report its architectural boundaries, without modifying files.` Check the host's hook/skill trace for the registered activation and actual skill loading. If unavailable, use manual invocation. The installer never marks a live host as verified based on a local fixture.

### What changes on disk

| Host | Default user-scoped registration |
| --- | --- |
| Codex | `$CODEX_HOME/hooks.json`, otherwise `~/.codex/hooks.json` |
| Claude Code | `$CLAUDE_CONFIG_DIR/settings.json`, otherwise `~/.claude/settings.json` |
| Gemini CLI | `~/.gemini/settings.json` |
| OpenCode | `$XDG_CONFIG_HOME/opencode/plugins/spa-prompt-hook.js`, otherwise `~/.config/opencode/plugins/spa-prompt-hook.js` |

For a nonstandard trusted config location, pass `--target` on install. The installer refuses malformed or duplicate-key JSON, symlink targets, and conflicting existing registrations; it does not attempt to parse JSONC comments. It preserves the semantic content of other JSON settings and creates a byte-for-byte backup before editing an existing config. It may normalize JSON formatting. Backups and adapter runtime/settings are stored under `~/.skill-prompt-architect/hooks-v1/<host>/`; existing host config backups can contain secrets, so keep that directory private and do not share it. The hook writes no prompt logs, transcripts, receipts or master prompts. The host itself may retain conversations normally. Uninstall disables the adapter first, removes only the exact owned registration, and preserves unrelated edits and backups; if the registration changed, it refuses to delete it and asks for manual reconciliation. The disabled runtime and backups remain. If the skill is removed, disable/uninstall its hook too. To refresh the installed adapter runtime after an upgrade, uninstall and reinstall it from the new trusted release. The installer does not rewrite a running host's current in-memory configuration.

On Windows, Claude Code uses its documented `command` + `args` exec form; Codex and Gemini use a static PowerShell encoded command to pass UTF-8 stdin to the fixed Python executable without interpolating user text into a shell. The encoded command is generated from local executable/settings paths only and can be inspected by decoding UTF-16LE Base64. No execution-policy bypass. If a host version or managed policy rejects this form, leave the adapter off and configure a supported command handler manually. Windows command quoting has offline tests; native Windows host execution remains unverified.

## Strict independent compilation (custom hosts)

This is the original `User -> compiler -> execution LLM` pipeline. The host must own an immutable context snapshot, identify user/compiler events, preserve non-text parts, and support replacement or augmentation at user privilege. It must invoke the real skill in a compile-only environment, with the user's approved model and data scope. Do not route compiler events back to the input hook. There is no safe generic assumption that a commercial host exposes all those capabilities. In particular, Codex and Claude Code context injection is not user-message replacement.

For application-controlled hosts, [`scripts/compiler_bridge.py`](../scripts/compiler_bridge.py) transports a compile ticket to a user-authorized executable via stdin/stdout. The compiler program is **not bundled**: use a real agent invocation that loads the installed skill, resolves the authorized context revision, performs required audits, and emits a ready/failed/needs-clarification status. A compiler unable to resolve the snapshot or complete required gates must return `failed` or `needs-clarification`. No API/provider is implicitly chosen. Configure the absolute executable and arguments in a trusted JSON file outside untrusted repositories:

```json
{
  "argv": ["/absolute/path/to/your-authorized-compiler", "--compile-only"],
  "timeout_seconds": 60
}
```

The above is a configuration template, not a bundled command. The program receives `{ "compiler_request": {...}, "skill_root": "..." }` on stdin, where `compiler_request` is the actual protocol ticket body. The host must make the authorized immutable snapshot available to that program through a trusted channel; the bridge does not scrape or export transcripts. The program returns a single JSON object on stdout, e.g. `{"status":"ready","master_prompt":"..."}`. It must not execute the user task. The bridge sets `SPA_HOOK_INTERNAL=1`, suppresses compiler stderr, imposes a bounded output and timeout, and binds the receipt itself. The host must ensure subprocess-tree cancellation and origin propagation; a trusted compiler can make model calls and retain its own history, so review its configuration and data handling. No shell expansion of prompt contents.

```bash
# Commands run by the host, not by the end user each turn.
python scripts/compiler_bridge.py - --compiler-config /trusted/compiler.json --execute-trusted-compiler
# Rebuild current metadata and invoke the existing strict final gate:
python scripts/prompt_hook.py finish -
```

Send the schema-1 request from [protocol.md](protocol.md) to the bridge. It returns either passthrough or `{ "schema": 1, "action": "receipt", "receipt": {...} }`. For `finish`, supply `{ "request": <CURRENT trusted request>, "receipt": <receipt from bridge> }`; never reuse an outdated request if the context or configuration changed. Deliver the resulting replace/augment action only at user privilege; on passthrough deliver the original request and disclose required notices. The new executable transport does not replace native `intercept` callbacks or the two-phase CLI. The included commercial adapters are deliberately inline-only; the strict bridge is not automatically wired to them.

## Sources and verification boundaries

Adapter contracts were checked against the published documentation (2026-12-07):

- [Codex Hooks](https://learn.chatgpt.com/docs/hooks)
- [Claude Code hooks reference](https://code.claude.com/docs/en/hooks)
- [Gemini CLI hooks reference](https://geminicli.com/docs/hooks/reference/)
- [OpenCode server plugin API](https://opencode.ai/docs/build/plugins/server/), [plugin discovery](https://opencode.ai/docs/plugins/), [migration from V1](https://opencode.ai/docs/migrate-v1)

Offline tests execute the installer in disposable homes, run actual Python subprocesses, and invoke both generated OpenCode plugin callbacks using Node.js with fixture events (V2 SDK shim). They do not prove compatibility with every shipped client version, Windows shell configuration, enterprise policies, real model behavior or future releases. Cursor and other hosts are not registered automatically by this release. Use manual operation or the documented strict protocol until a verified integration exists.
