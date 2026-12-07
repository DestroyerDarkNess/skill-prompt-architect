#!/usr/bin/env python3
"""Run the trusted bundled offline release checks in isolated subprocesses."""
import argparse
import os
from pathlib import Path
import re
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parents[1]


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--timeout', type=int, default=180, help='seconds per module (default: 180)')
    args = parser.parse_args(argv)
    if not 1 <= args.timeout <= 3600:
        parser.error('timeout must be between 1 and 3600 seconds')
    modules = sorted((ROOT / 'tests').glob('test_*.py'))
    if not modules:
        print('No test modules found.', file=sys.stderr)
        return 1
    commands = [('structure', [sys.executable, 'tests/validate.py'])]
    commands += [(m.name, [sys.executable, '-m', 'unittest', 'discover', '-s', 'tests', '-p', m.name]) for m in modules]
    # Keep state outside the repository and prevent untrusted ambient Python import overrides.
    env = dict(os.environ, PYTHONDONTWRITEBYTECODE='1', PYTHONIOENCODING='utf-8')
    env.pop('PYTHONPATH', None)
    env.pop('PYTHONOPTIMIZE', None)
    env.pop('PYTHONWARNINGS', None)
    failed = []
    confirmed = 0
    for name, command in commands:
        started = time.monotonic()
        try:
            p = subprocess.run(command, cwd=ROOT, env=env, stdin=subprocess.DEVNULL,
                               capture_output=True, encoding='utf-8', errors='replace', timeout=args.timeout)
        except (subprocess.TimeoutExpired, OSError) as exc:
            print(f'UNCONFIRMED {name}: {type(exc).__name__}', flush=True)
            failed.append(name)
            continue
        output = p.stdout + '\n' + p.stderr
        count = re.search(r'(?m)^Ran (\d+) tests? in ', output)
        # A zero exit alone is not evidence of a complete test suite. Do not count skips as passes.
        complete = (name == 'structure' or (count is not None and int(count.group(1)) > 0
                    and re.search(r'(?m)^OK\s*$', p.stderr) is not None))
        if p.returncode or not complete:
            failed.append(name)
            print(f'FAIL {name} (exit {p.returncode})\n{output}', flush=True)
        else:
            n = int(count.group(1)) if name != 'structure' else 0
            confirmed += n
            print(f'PASS {name}: {n if name != "structure" else "structural checks"} ({time.monotonic()-started:.2f}s)', flush=True)
    print(f'Confirmed tests: {confirmed}; failed/unconfirmed suites: {len(failed)}', flush=True)
    if failed:
        print('Review: ' + ', '.join(failed))
    return int(bool(failed))


if __name__ == '__main__':
    sys.exit(main())
