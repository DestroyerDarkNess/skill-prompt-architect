"""Explicit, reversible installation of optional host hook adapters (stdlib only)."""
import argparse
import base64
import hashlib
import json
import os
from pathlib import Path
import re
import shlex
import stat
import shutil
import subprocess
import sys
import tempfile
import uuid

SKILL = Path(__file__).resolve().parents[1]
ASSETS = SKILL / 'hooks' / 'integrations'
sys.path.insert(0, str(ASSETS))
from host_hook import HOST_EVENTS, MARKER, load, validate_settings

DEFAULT = {'enabled': False, 'scope': 'tasks', 'engineering_mode': 'Auto', 'lifecycle': 'Hybrid'}


def digest(raw):
    return hashlib.sha256(raw).hexdigest()


def bytes_json(obj):
    return (json.dumps(obj, ensure_ascii=True, indent=2, allow_nan=False) + '\n').encode('utf-8')


def atomic(path, raw, expected=None):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True, mode=0o700)
    if path.is_symlink():
        raise ValueError(f'Refusing symlink: {path}')
    if expected is not None and (not path.is_file() or path.read_bytes() != expected):
        raise ValueError(f'File changed during operation: {path}')
    fd, temp = tempfile.mkstemp(prefix='.spa-', dir=path.parent)
    try:
        with os.fdopen(fd, 'wb') as f:
            f.write(raw)
            f.flush()
            os.fsync(f.fileno())
        if expected is not None and (path.is_symlink() or not path.is_file() or path.read_bytes() != expected):
            raise ValueError(f'File changed during operation: {path}')
        if expected is not None and os.name != 'nt':
            os.chmod(temp, stat.S_IMODE(path.stat().st_mode))
        os.replace(temp, path)
    finally:
        if os.path.exists(temp):
            os.unlink(temp)


def host_target(host, home, env):
    if host == 'codex':
        return Path(env.get('CODEX_HOME') or home / '.codex') / 'hooks.json'
    if host == 'claude-code':
        return Path(env.get('CLAUDE_CONFIG_DIR') or home / '.claude') / 'settings.json'
    if host == 'gemini-cli':
        return home / '.gemini' / 'settings.json'
    return Path(env.get('XDG_CONFIG_HOME') or home / '.config') / 'opencode' / 'plugins' / 'spa-prompt-hook.js'


def shell_command(argv, windows=False):
    if not windows:
        return shlex.join(argv)
    # Works when the host launches either cmd.exe or PowerShell. No untrusted
    # interpolation, PATH-dependent Python, execution-policy changes or prompt args.
    q = lambda v: "'" + v.replace("'", "''") + "'"
    script = ('$OutputEncoding = [System.Text.UTF8Encoding]::new($false); '
              '[Console]::InputEncoding = [System.Text.UTF8Encoding]::new($false); '
              '$data = [Console]::In.ReadToEnd(); $data | & ' + ' '.join(q(x) for x in argv) + '; exit $LASTEXITCODE')
    return 'powershell.exe -NoProfile -NonInteractive -EncodedCommand ' + base64.b64encode(script.encode('utf-16-le')).decode('ascii')


def group_for(host, argv, windows=None):
    if host == 'claude-code':
        hook = {'type': 'command', 'command': argv[0], 'args': argv[1:], 'timeout': 5}
    else:
        hook = {'type': 'command', 'command': shell_command(argv, os.name == 'nt' if windows is None else windows), 'timeout': 5000 if host == 'gemini-cli' else 5}
        if host == 'gemini-cli':
            hook['name'] = 'skill-prompt-architect-activation'
    return {'hooks': [hook]}


def get_groups(obj, event, create=False):
    if not isinstance(obj, dict):
        raise ValueError('Host config must be a JSON object')
    if create:
        obj.setdefault('hooks', {})
    hooks = obj.get('hooks', {})
    if not isinstance(hooks, dict):
        raise ValueError('Invalid hooks object')
    if create:
        hooks.setdefault(event, [])
    groups = hooks.get(event, [])
    if not isinstance(groups, list) or any(not isinstance(g, dict) or not isinstance(g.get('hooks'), list) for g in groups):
        raise ValueError('Invalid hook groups; no changes made')
    return groups


def detect_opencode():
    exe = shutil.which('opencode')
    if not exe:
        raise ValueError('OpenCode CLI not found on PATH. For Desktop, check its version and run install --host opencode-v1 --enable or install --host opencode-v2 --enable. No CLI installation is required for an explicit major.')
    # Windows shell shims are not executed through a shell; explicit major works.
    try:
        p = subprocess.run([exe, '--version'], capture_output=True, text=True, timeout=5, check=True)
    except (OSError, subprocess.SubprocessError) as exc:
        raise ValueError('Cannot determine OpenCode major; specify opencode-v1 or opencode-v2') from exc
    m = re.search(r'(?<!\d)([12])\.\d+\.\d+', p.stdout)
    if not m:
        raise ValueError('Unsupported or unknown OpenCode major; choose a documented integration')
    return 'opencode-v' + m.group(1)


class Installation:
    def __init__(self, host, home=None, env=None):
        self.host = host
        self.home = Path.home() if home is None else Path(home)
        self.env = os.environ if env is None else env
        self.root = self.home / '.skill-prompt-architect' / 'hooks-v1' / host
        self.settings = self.root / 'settings.json'
        self.script = self.root / 'host_hook.py'
        self.registry = self.root / 'registration.json'
        self.event = HOST_EVENTS[host]

    def record(self):
        obj = load(self.registry)
        if not isinstance(obj, dict) or obj.get('schema') != 1 or obj.get('host') != self.host:
            raise ValueError('Invalid registration record')
        return obj

    def backup(self, raw):
        path = self.root / 'backups' / (uuid.uuid4().hex + '.json.bak')
        atomic(path, raw)
        return str(path)

    def plugin_bytes(self, argv):
        # The v1/v2 definitions are separate, and the plugin is generated with
        # literal fixed paths, never string-evaluated user prompts.
        cfg = {'python': argv[0], 'script': str(self.script), 'host': self.host, 'settings': str(self.settings)}
        common = (ASSETS / 'opencode-common.js').read_text(encoding='utf-8')
        body = (ASSETS / (self.host + '.js')).read_text(encoding='utf-8')
        return (common.replace('__SPA_CONFIG__', json.dumps(cfg, ensure_ascii=True)) + '\n' + body).encode('utf-8')

    def install(self, target=None, enable=False):
        target = Path(target).expanduser().absolute() if target else host_target(self.host, self.home, self.env).absolute()
        if self.registry.exists():
            rec = self.record()
            if Path(rec['target']) != target:
                raise ValueError('Already registered at another target; uninstall first')
            if not self.registered(rec):
                raise ValueError('Registration changed; disable and reconcile before reinstalling')
            if enable:
                self.configure(enabled=True)
            return self.status()
        if target.is_symlink():
            raise ValueError('Refusing symlink host target')
        # Avoid both OpenCode APIs registering simultaneously for one target.
        if self.host.startswith('opencode-'):
            other = 'opencode-v2' if self.host.endswith('v1') else 'opencode-v1'
            other_registry = self.root.parent / other / 'registration.json'
            if other_registry.exists():
                raise ValueError('Another OpenCode major is registered; uninstall it first')
        argv = [str(Path(sys.executable).absolute()), '-I', str(self.script), self.host, str(self.settings)]
        old = None
        rec = {'schema': 1, 'host': self.host, 'target': str(target), 'argv': argv, 'strategy': 'inline'}
        if self.host.startswith('opencode-'):
            if target.suffix not in ('.js', '.ts'):
                raise ValueError('OpenCode target must be a .js or .ts plugin file')
            if target.exists():
                raise ValueError('Plugin destination already exists; will not overwrite')
            raw = self.plugin_bytes(argv)
            rec.update(kind='plugin', plugin_sha256=digest(raw))
        else:
            old = target.read_bytes() if target.exists() else None
            obj = load(target) if old is not None else {}
            group = group_for(self.host, argv)
            groups = get_groups(obj, self.event, create=True)
            if group in groups or any('skill-prompt-architect-activation' == h.get('name') or str(self.script) in str(h.get('command', '')) or str(self.script) in (h.get('args') or []) for g in groups for h in g['hooks'] if isinstance(h, dict)):
                raise ValueError('Existing or orphaned registration; will not duplicate it')
            groups.append(group)
            raw = bytes_json(obj)
            rec.update(kind='json', group=group)
        # Complete preflight before altering host configuration; disabled until
        # the registration succeeds. Backups never contain hook input data.
        if old is not None:
            rec['backup'] = self.backup(old)
        atomic(self.script, (ASSETS / 'host_hook.py').read_bytes())
        atomic(self.settings, bytes_json(DEFAULT))
        atomic(self.registry, bytes_json(rec))
        try:
            if old is None and target.exists():
                raise ValueError('Host target appeared during installation')
            atomic(target, raw, old)
        except BaseException:
            self.registry.unlink(missing_ok=True)
            raise
        if enable:
            self.configure(enabled=True)
        return self.status()

    def registered(self, rec):
        target = Path(rec['target'])
        if not target.is_file() or target.is_symlink():
            return False
        if rec['kind'] == 'plugin':
            return digest(target.read_bytes()) == rec['plugin_sha256']
        return get_groups(load(target), self.event).count(rec['group']) == 1

    def configure(self, **changes):
        if not self.registry.is_file():
            raise ValueError('Install the hook first')
        old = self.settings.read_bytes()
        cfg = validate_settings(load(self.settings))
        cfg.update(changes)
        validate_settings(cfg)
        if cfg['enabled'] and not self.registered(self.record()):
            raise ValueError('Registration missing or modified; cannot enable')
        atomic(self.settings, bytes_json(cfg), old)
        return self.status()

    def status(self):
        result = {'host': self.host, 'strategy': 'inline', 'pre_llm_compilation': False,
                  'installed': self.registry.is_file(), 'state_dir': str(self.root), 'enabled': False}
        if result['installed']:
            rec = self.record()
            result.update(target=rec['target'], registered=self.registered(rec), settings=validate_settings(load(self.settings)))
            result['enabled'] = result['settings']['enabled'] and result['registered']
        return result

    def uninstall(self):
        if not self.registry.exists():
            return self.status()
        rec = self.record()
        # Disable first, even if the host registration was manually edited.
        if self.settings.exists():
            atomic(self.settings, bytes_json(DEFAULT))
        target = Path(rec['target'])
        if target.exists():
            if not self.registered(rec):
                raise ValueError('Hook disabled; host registration differs. No foreign entries removed. Reconcile manually.')
            if rec['kind'] == 'plugin':
                target.unlink()
            else:
                old = target.read_bytes()
                obj = load(target)
                get_groups(obj, self.event).remove(rec['group'])
                if not obj['hooks'][self.event]:
                    del obj['hooks'][self.event]
                # Keep the file and any other settings, including empty objects.
                self.backup(old)
                atomic(target, bytes_json(obj), old)
        self.registry.unlink()
        return self.status()

    def doctor(self):
        status = self.status()
        if not status.get('registered'):
            raise ValueError('Hook registration is not present or has changed')
        argv = self.record()['argv']
        event = {'hook_event_name': self.event, 'prompt': 'Implement a safe API migration.'}
        p = subprocess.run(argv, input=bytes_json(event), stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=8, check=True)
        obj = json.loads(p.stdout)
        actual = obj.get('additional_context') or obj.get('hookSpecificOutput', {}).get('additionalContext')
        expected = status['enabled']
        if bool(actual and MARKER in actual) != expected or obj.get('notice') or obj.get('systemMessage'):
            raise ValueError('Local hook self-test failed')
        status['local_fixture_passed'] = True
        status['live_host_verified'] = False
        return status


OPENCODE_HOSTS = ('opencode-v1', 'opencode-v2')


def registered_opencode(home=None, env=None):
    """Resolve an owned registration, not a guessed desktop or CLI version."""
    matches = [h for h in OPENCODE_HOSTS if Installation(h, home, env).registry.is_file()]
    if len(matches) > 1:
        raise ValueError('Multiple OpenCode registrations found; use an explicit host major to inspect and reconcile them')
    return matches[0] if matches else None


def uninstalled_opencode():
    return {'host': 'opencode', 'resolved_host': None, 'installed': False,
            'registered': False, 'enabled': False, 'live_host_verified': False,
            'next_step': 'Install the matching adapter: install --host opencode-v1 --enable or install --host opencode-v2 --enable. Check the actual host version first. For Codex Desktop, use --host codex instead.'}


def resolve_host(host, action, home=None, env=None):
    if host != 'opencode':
        return host
    owned = registered_opencode(home, env)
    if owned:
        return owned
    if action == 'install':
        return detect_opencode()
    if action in ('status', 'uninstall'):
        return None
    raise ValueError('No OpenCode hook registered. Install the hook first with the verified host major (opencode-v1 or opencode-v2). If you use Codex Desktop, select --host codex.')


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('action', choices=('install', 'uninstall', 'enable', 'disable', 'status', 'configure', 'doctor'))
    p.add_argument('--host', required=True, choices=tuple(HOST_EVENTS) + ('opencode',))
    p.add_argument('--target', help='Explicit host JSON file or OpenCode plugin .js path (install only)')
    p.add_argument('--enable', action='store_true', help='Enable on install; otherwise disabled')
    p.add_argument('--scope', choices=('tasks', 'all-user-text'))
    p.add_argument('--engineering-mode', choices=('Auto', 'Light', 'Full'))
    p.add_argument('--lifecycle', choices=('Hybrid', 'Greenfield', 'Brownfield'))
    args = p.parse_args(argv)
    try:
        if args.action != 'install' and (args.target or args.enable):
            p.error('--target and --enable apply only to install')
        if args.action != 'configure' and any(getattr(args, k) is not None for k in ('scope', 'engineering_mode', 'lifecycle')):
            p.error('scope, mode and lifecycle apply only to configure')
        host = resolve_host(args.host, args.action)
        if host is None:
            print(json.dumps(uninstalled_opencode(), indent=2, ensure_ascii=True))
            return 0
        inst = Installation(host)
        if args.action == 'install':
            result = inst.install(args.target, args.enable)
        elif args.action == 'configure':
            changes = {key: getattr(args, key) for key in ('scope', 'engineering_mode', 'lifecycle') if getattr(args, key) is not None}
            result = inst.configure(**changes)
        elif args.action in ('enable', 'disable'):
            result = inst.configure(enabled=args.action == 'enable')
        else:
            result = getattr(inst, args.action)()
        print(json.dumps(result, indent=2, ensure_ascii=True))
        return 0
    except (OSError, ValueError, TypeError, KeyError, subprocess.SubprocessError) as exc:
        print('Hook installer: ' + str(exc), file=sys.stderr)
        return 2


if __name__ == '__main__':
    sys.exit(main())
