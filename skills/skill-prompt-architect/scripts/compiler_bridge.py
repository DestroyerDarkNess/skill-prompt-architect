"""Opt-in subprocess transport for the strict two-phase, host-neutral hook.

The caller owns trusted request metadata, exact snapshot access, cancellation,
context revalidation, and delivery. The configured program must be a real
compile-only skill agent, not a template rewriter. No default model or network.
"""
import argparse
import json
import os
from pathlib import Path
import subprocess
import sys
import threading

sys.path.insert(0, str(Path(__file__).resolve().parent))
from prompt_hook import prepare, normalize, MAX_MASTER_BYTES
from research import read_json, shape, require

MAX_OUTPUT = 512 * 1024


def validated_command(cfg):
    shape(cfg, ('argv',), ('timeout_seconds',))
    argv = cfg['argv']
    require(isinstance(argv, list) and 1 <= len(argv) <= 64 and all(isinstance(s, str) and s and '\x00' not in s and len(s) <= 4096 for s in argv), 'invalid compiler argv')
    exe = Path(argv[0])
    require(exe.is_absolute() and exe.is_file() and exe.suffix.lower() not in ('.cmd', '.bat', '.ps1'), 'compiler must be an absolute executable, not a shell shim')
    timeout = cfg.get('timeout_seconds', 60)
    require(type(timeout) is int and 1 <= timeout <= 180, 'invalid compiler timeout')
    return argv, timeout


def run_bounded(argv, payload, timeout):
    # stdin/stdout are pipes, never temporary prompt files. The caller must trust
    # the compiler, which can make provider calls and may retain its own history.
    env = dict(os.environ, SPA_HOOK_INTERNAL='1')
    p = subprocess.Popen(argv, shell=False, stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                         stderr=subprocess.DEVNULL, env=env)
    data = bytearray()
    failed = []
    def read():
        try:
            while True:
                chunk = p.stdout.read(8192)
                if not chunk:
                    break
                if len(data) + len(chunk) > MAX_OUTPUT:
                    failed.append(True)
                    p.kill()
                    break
                data.extend(chunk)
        except (OSError, ValueError):
            failed.append(True)
    def write():
        try:
            with p.stdin:
                p.stdin.write(payload)
        except (OSError, ValueError):
            failed.append(True)
    reader = threading.Thread(target=read, daemon=True)
    writer = threading.Thread(target=write, daemon=True)
    reader.start(); writer.start()
    try:
        p.wait(timeout=timeout)
        reader.join(timeout=1); writer.join(timeout=1)
        require(not failed and not reader.is_alive() and not writer.is_alive() and p.returncode == 0, 'compiler failed')
        return bytes(data)
    finally:
        if p.poll() is None:
            p.kill(); p.wait()
        # Don't block on a descendant that inherited a pipe. The host owns process-tree cancellation.
        if not reader.is_alive():
            p.stdout.close()


def invoke(request, config, runner=run_bounded):
    req = normalize(request)
    ticket = prepare(req)
    if ticket['action'] != 'compile':
        return ticket
    receipt = {'schema': 1, 'request_sha256': ticket['request_sha256'], 'status': 'failed'}
    try:
        argv, timeout = validated_command(config)
        # Pass the exact compiler request and actual entrypoint locator. The
        # trusted agent must resolve the authorized snapshot and complete the gates.
        payload = json.dumps({'compiler_request': ticket['compiler_request'],
                              'skill_root': str(Path(__file__).resolve().parents[1])}, ensure_ascii=True).encode('utf-8')
        raw = runner(argv, payload, timeout)
        require(len(raw) <= MAX_OUTPUT, 'compiler output too large')
        def unique(pairs):
            result = {}
            for k, v in pairs:
                require(k not in result, 'duplicate output key')
                result[k] = v
            return result
        value = json.loads(raw.decode('utf-8'), object_pairs_hook=unique)
        shape(value, ('status',), ('master_prompt',))
        status = value['status']
        require(status in ('ready', 'failed', 'needs-clarification'), 'invalid compiler status')
        if status == 'ready':
            master = value.get('master_prompt')
            require(isinstance(master, str) and master.strip() and len(master.encode('utf-8')) <= MAX_MASTER_BYTES, 'invalid master prompt')
            receipt.update(status=status, master_prompt=master)
        else:
            receipt['status'] = status
    except (OSError, ValueError, TypeError, KeyError, UnicodeError, RecursionError, subprocess.SubprocessError):
        pass
    # Never deliver a result here. The host must call finish using its CURRENT
    # request and current settings/context snapshot (not the original ticket).
    return {'schema': 1, 'action': 'receipt', 'receipt': receipt}


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('request', help='trusted host request JSON or - for stdin')
    p.add_argument('--compiler-config', required=True, help='trusted JSON file containing absolute argv and optional timeout_seconds')
    p.add_argument('--execute-trusted-compiler', action='store_true', required=True)
    a = p.parse_args(argv)
    try:
        result = invoke(read_json(a.request), read_json(a.compiler_config))
        print(json.dumps(result, ensure_ascii=True, allow_nan=False))
        return 0
    except (OSError, ValueError, TypeError, RecursionError):
        print('Invalid compiler bridge request; preserve the original message.', file=sys.stderr)
        return 2


if __name__ == '__main__':
    sys.exit(main())
