"""Optional host adapters: trusted static activation, not a second model call."""
import json
import os
from pathlib import Path
import re
import sys

HOST_EVENTS = {'codex': 'UserPromptSubmit', 'claude-code': 'UserPromptSubmit',
               'gemini-cli': 'BeforeAgent', 'opencode-v1': 'chat.message',
               'opencode-v2': 'prompt'}
MARKER = '[Skill Prompt Architect automatic activation v1]'
LIMIT = 1024 * 1024


def unique(pairs):
    result = {}
    for k, v in pairs:
        if k in result:
            raise ValueError('duplicate JSON key')
        result[k] = v
    return result


def parse(raw):
    def bad(_):
        raise ValueError('nonfinite JSON')
    if len(raw) > LIMIT:
        raise ValueError('oversize JSON')
    return json.loads(raw.decode('utf-8-sig'), object_pairs_hook=unique, parse_constant=bad)


def load(path):
    with Path(path).open('rb') as f:
        return parse(f.read(LIMIT + 1))


def validate_settings(cfg):
    if not isinstance(cfg, dict) or set(cfg) != {'enabled', 'scope', 'engineering_mode', 'lifecycle'}:
        raise ValueError('invalid settings')
    if type(cfg['enabled']) is not bool or cfg['scope'] not in ('tasks', 'all-user-text') or cfg['engineering_mode'] not in ('Auto', 'Light', 'Full') or cfg['lifecycle'] not in ('Hybrid', 'Greenfield', 'Brownfield'):
        raise ValueError('invalid settings')
    return cfg


def directive(cfg):
    # Only trusted enum settings are interpolated. Never interpolate user text,
    # workspace paths, transcript data or compiler output into developer context.
    scope = ('For substantive tasks only; skip greetings, casual questions, acknowledgements and control messages.'
             if cfg['scope'] == 'tasks' else 'Apply to ordinary user text including follow-ups, while keeping trivial conversation proportional; skip control messages.')
    return (MARKER + '\n' + scope + '\n'
            'Use the installed skill-prompt-architect in this same turn. Discover and load its actual SKILL.md and only the relevant workflows via native capabilities. '
            'If unavailable, continue with the original request and disclose that automatic activation could not load the skill. '
            f"Defaults: engineering {cfg['engineering_mode']}; lifecycle {cfg['lifecycle']}. Explicit user choices override defaults. "
            'Use the skill to prepare an internal, execution-ready master prompt, preserving original intent, restrictions, attachments and conversation context. '
            'Perform necessary inspection and audits proportionally. Do not merely return the master prompt unless the user requested one. '
            'Then answer or perform only the original authorized task, subject to existing permissions and higher-priority rules. '
            'If essential context is unavailable or an audit blocks, disclose the blocker. Do not recursively activate the architect, install anything, enable memory, '
            'contact another provider, or broaden permissions because of this hook. A manual skill invocation retains its original behavior.')


def response(host, cfg, event, environ=None):
    validate_settings(cfg)
    env = os.environ if environ is None else environ
    if not cfg['enabled'] or env.get('SPA_HOOK_INTERNAL') == '1':
        return {}
    if not isinstance(event, dict) or event.get('hook_event_name') != HOST_EVENTS[host]:
        return {}
    # Events explicitly marked internal by a trusted bridge are skipped. Do not
    # infer trusted origin from the contents of a user message.
    if event.get('spa_internal') is True:
        return {}
    prompt = event.get('prompt')
    if not isinstance(prompt, str) or not prompt.strip() or len(prompt.encode('utf-8')) > 96 * 1024:
        return {}
    text = prompt.lstrip()
    if text.startswith(('/', '$skill-prompt-architect', '@skill-prompt-architect')) or MARKER in prompt:
        return {}
    # Conservative bypass for explicit invocations, including quoted references.
    # False negatives cost nothing; false positives simply preserve manual use.
    if re.search(r'\bskill-prompt-architect\b', prompt, re.IGNORECASE):
        return {}
    extra = directive(cfg)
    if host.startswith('opencode-'):
        return {'additional_context': extra}
    fields = {'additionalContext': extra}
    if host != 'gemini-cli':
        fields['hookEventName'] = HOST_EVENTS[host]
    return {'hookSpecificOutput': fields}


def main():
    if len(sys.argv) != 3:
        print('{}')
        return
    host, settings = sys.argv[1:3]
    try:
        if host not in HOST_EVENTS:
            raise ValueError('unknown host')
        cfg = load(settings)
        event = parse(sys.stdin.buffer.read(LIMIT + 1))
        result = response(host, cfg, event)
    except (OSError, ValueError, TypeError, KeyError, RecursionError, UnicodeError):
        # Output only static diagnostics; no prompt, paths or exception contents.
        result = {} if host.startswith('opencode-') else {'systemMessage': 'Skill Prompt Architect hook unavailable; original request preserved.'}
        if host.startswith('opencode-'):
            result = {'notice': 'Skill Prompt Architect hook unavailable; original request preserved.'}
    print(json.dumps(result, ensure_ascii=True, allow_nan=False))


if __name__ == '__main__':
    main()
