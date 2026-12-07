#!/usr/bin/env python3
"""Explicit, local, paired outcome benchmarking. Python 3.9+, no dependencies."""
import argparse
import hashlib
import json
import math
import os
import platform
import re
import subprocess
import sys
import tempfile
import time
import uuid
from pathlib import Path

SCHEMA = 1
MAX_FILES = 20000
MAX_BYTES = 256 * 1024 * 1024
ID = re.compile(r'[A-Za-z0-9][A-Za-z0-9_.+-]{0,79}\Z')
DIGEST = re.compile(r'[0-9a-f]{64}\Z')
STATES = {'pass', 'fail', 'timeout', 'unavailable', 'not-run'}
IGNORED = {'.git', '.venv', 'venv', 'node_modules', '__pycache__', '.pytest_cache', '.ruff_cache', '.mypy_cache', '.tox', '.coverage', '.env', 'dist', 'build'}
REVIEWS = {'maintainability', 'scope_fit', 'readability', 'user_satisfaction', 'security_review'}
METRICS = {'input_tokens', 'output_tokens', 'agent_seconds', 'cost_usd'}


class Invalid(ValueError):
    pass


def require(condition, message):
    if not condition:
        raise Invalid(message)


def identifier(value):
    require(isinstance(value, str) and ID.fullmatch(value), 'expected non-sensitive identifier')
    return value


def fields(obj, required, optional=()):
    require(isinstance(obj, dict) and set(required) <= set(obj) <= set(required) | set(optional), 'invalid object fields')


def load(path):
    with Path(path).open('r', encoding='utf-8') as f:
        return json.load(f)


def sha(data):
    return hashlib.sha256(data).hexdigest()


def canonical(obj):
    return json.dumps(obj, sort_keys=True, separators=(',', ':'), ensure_ascii=False, allow_nan=False).encode('utf-8')


def file_hash(path):
    h = hashlib.sha256()
    size = 0
    with Path(path).open('rb') as f:
        for block in iter(lambda: f.read(65536), b''):
            size += len(block)
            h.update(block)
    return h.hexdigest(), size


def child(root, relative):
    require(isinstance(relative, str) and relative and not Path(relative).is_absolute() and '..' not in Path(relative).parts, 'use a relative path without parent traversal')
    p = root / relative
    require(p.resolve().is_relative_to(root.resolve()), 'path escapes root')
    require(not any(part.is_symlink() for part in [p, *p.parents] if part != root and part.is_relative_to(root)), 'symlinks are not supported')
    return p


def snapshot(root, selections):
    """Hash declared deliverables, not dependencies or transient caches."""
    root = Path(root).resolve()
    require(root.is_dir() and selections, 'workspace and artifact selections required')
    entries = {}
    total = 0
    for selection in selections:
        start = child(root, selection)
        require(start.exists(), 'declared artifact missing')
        if start.is_dir():
            paths = []
            for directory, dirs, files in os.walk(start, followlinks=False):
                dirs[:] = sorted(d for d in dirs if d not in IGNORED and not (Path(directory) / d).is_symlink())
                paths.extend(Path(directory) / name for name in sorted(files) if name not in IGNORED and not name.endswith(('.pyc', '.pyo')))
                require(len(paths) <= MAX_FILES, 'too many artifact files')
        else:
            paths = [start]
        for p in paths:
            require(not p.is_symlink() and p.is_file(), 'artifact must be a regular file')
            name = p.relative_to(root).as_posix()
            if name in entries:
                continue
            require(len(entries) < MAX_FILES and total + p.stat().st_size <= MAX_BYTES, 'artifact size limit exceeded')
            digest, size = file_hash(p)
            entries[name] = [digest, size]
            total += size
            require(total <= MAX_BYTES, 'artifact size limit exceeded')
    require(entries, 'empty artifact snapshot')
    return {'sha256': sha(canonical(entries)), 'files': len(entries), 'bytes': total}


def case_spec(path):
    path = Path(path).resolve()
    obj = load(path)
    fields(obj, ('case_id', 'task_file', 'inventory_file', 'context_file', 'agent', 'model', 'environment', 'settings_file', 'harness_files', 'checks'))
    control = {key: identifier(obj[key]) for key in ('case_id', 'agent', 'model', 'environment')}
    for key in ('task_file', 'inventory_file', 'context_file', 'settings_file'):
        source = child(path.parent, obj[key])
        require(source.is_file(), 'control file missing')
        control[key.replace('_file', '_sha256')] = file_hash(source)[0]
    harness = obj['harness_files']
    require(isinstance(harness, list) and len(harness) <= 64, 'invalid harness file list')
    harness_hashes = {}
    for name in harness:
        source = child(path.parent, name)
        require(source.is_file(), 'harness file missing')
        require(name not in harness_hashes, 'duplicate harness file')
        harness_hashes[name] = file_hash(source)[0]
    control['harness_sha256'] = sha(canonical(harness_hashes))
    checks = obj['checks']
    require(isinstance(checks, list) and 0 < len(checks) <= 64, 'expected 1–64 checks')
    seen = set()
    for check in checks:
        fields(check, ('id', 'argv', 'timeout_seconds', 'required'))
        cid = identifier(check['id'])
        require(cid not in seen, 'duplicate check ID')
        seen.add(cid)
        argv = check['argv']
        require(isinstance(argv, list) and 0 < len(argv) <= 64 and all(isinstance(v, str) and 0 < len(v) <= 4096 and '\x00' not in v for v in argv), 'invalid command arguments')
        require(type(check['timeout_seconds']) is int and 1 <= check['timeout_seconds'] <= 3600, 'invalid timeout')
        require(type(check['required']) is bool, 'required must be boolean')
    require(any(c['required'] for c in checks), 'at least one required check')
    control['checks_sha256'] = sha(canonical(checks))
    control['runner'] = {'os': platform.system(), 'release': platform.release(), 'machine': platform.machine(), 'python': platform.python_version()}
    return control, checks


def execute(check, workspace, authorized):
    result = {'id': check['id'], 'required': check['required'], 'status': 'not-run', 'exit_code': None, 'seconds': None, 'stdout_sha256': None, 'stderr_sha256': None}
    if not authorized:
        return result
    start = time.monotonic()
    with tempfile.TemporaryFile() as out, tempfile.TemporaryFile() as err:
        try:
            proc = subprocess.run(check['argv'], cwd=str(workspace), stdin=subprocess.DEVNULL, stdout=out, stderr=err, timeout=check['timeout_seconds'], shell=False, check=False)
            result['exit_code'] = proc.returncode
            result['status'] = 'pass' if proc.returncode == 0 else 'fail'
        except subprocess.TimeoutExpired:
            result['status'] = 'timeout'
        except OSError:
            result['status'] = 'unavailable'
        result['seconds'] = round(time.monotonic() - start, 6)
        for stream, key in [(out, 'stdout_sha256'), (err, 'stderr_sha256')]:
            stream.seek(0)
            h = hashlib.sha256()
            for block in iter(lambda: stream.read(65536), b''):
                h.update(block)
            result[key] = h.hexdigest()
    return result


def observations(path, allowed, ratings=False):
    if not path:
        return {}
    obj = load(path)
    require(isinstance(obj, dict) and set(obj) <= allowed, 'unknown observation field')
    for key, value in obj.items():
        require(type(value) in (int, float) and math.isfinite(value), 'invalid observation number')
        if ratings:
            require(type(value) is int and 1 <= value <= 5, 'review ratings must be integers 1–5')
        else:
            require(value >= 0 and (not key.endswith('_tokens') or type(value) is int), 'invalid metric')
    return obj


def capture(args):
    control, checks = case_spec(args.case)
    root = Path(args.workspace).resolve()
    before = snapshot(root, args.artifact)
    prompt = Path(args.prompt)
    require(prompt.is_file(), 'prompt file missing')
    prompt_hash, prompt_bytes = file_hash(prompt)
    require(prompt_bytes > 0, 'empty prompt')
    review = observations(args.review, REVIEWS, ratings=True)
    metrics = observations(args.metrics, METRICS)
    variant, pair = identifier(args.variant), identifier(args.pair)
    version = identifier(args.version)
    # Refuse accidental overwrite before executing user-approved commands.
    if args.output:
        target = Path(args.output).resolve()
        require(not target.exists() and target.parent.is_dir(), 'output must be a new file in an existing directory')
        require(not target.is_relative_to(root), 'store reports outside the evaluated workspace')
    results = [execute(c, root, args.execute_trusted_checks) for c in checks]
    try:
        unchanged = before == snapshot(root, args.artifact) and (prompt_hash, prompt_bytes) == file_hash(prompt) and control == case_spec(args.case)[0]
    except (OSError, Invalid, ValueError):
        unchanged = False
    return {'schema': SCHEMA, 'kind': 'outcome-run', 'run_id': uuid.uuid4().hex, 'control': control, 'variant': variant, 'version': version, 'mode': args.mode, 'pair': pair, 'artifact': before, 'prompt_sha256': prompt_hash, 'prompt_bytes': prompt_bytes, 'unchanged': unchanged, 'checks': results, 'human_review': review, 'reported_metrics': metrics}


def validate_run(r):
    fields(r, ('schema','kind','run_id','control','variant','version','mode','pair','artifact','prompt_sha256','prompt_bytes','unchanged','checks','human_review','reported_metrics'))
    require(r['schema'] == SCHEMA and r['kind'] == 'outcome-run', 'unsupported report schema')
    for key in ('run_id', 'variant', 'version', 'pair'):
        identifier(r[key])
    require(r['mode'] in ('Light','Full') and type(r['unchanged']) is bool, 'invalid run mode or state')
    control = r['control']
    fields(control, ('case_id','agent','model','environment','task_sha256','inventory_sha256','context_sha256','settings_sha256','harness_sha256','checks_sha256','runner'))
    for key in ('case_id','agent','model','environment'):
        identifier(control[key])
    for key in ('task_sha256','inventory_sha256','context_sha256','settings_sha256','harness_sha256','checks_sha256'):
        require(isinstance(control[key], str) and DIGEST.fullmatch(control[key]), 'invalid control digest')
    fields(control['runner'], ('os','release','machine','python'))
    require(all(isinstance(v, str) and len(v) <= 512 for v in control['runner'].values()), 'invalid runner')
    fields(r['artifact'], ('sha256','files','bytes'))
    for digest in (r['artifact']['sha256'], r['prompt_sha256']):
        require(isinstance(digest, str) and DIGEST.fullmatch(digest), 'invalid digest')
    require(type(r['artifact']['files']) is int and r['artifact']['files'] > 0 and type(r['artifact']['bytes']) is int and r['artifact']['bytes'] >= 0 and type(r['prompt_bytes']) is int and r['prompt_bytes'] > 0, 'invalid sizes')
    require(isinstance(r['checks'], list) and 0 < len(r['checks']) <= 64, 'invalid checks')
    seen = set()
    for c in r['checks']:
        fields(c, ('id','required','status','exit_code','seconds','stdout_sha256','stderr_sha256'))
        identifier(c['id'])
        require(c['id'] not in seen and type(c['required']) is bool and c['status'] in STATES, 'invalid or duplicate check')
        seen.add(c['id'])
        if c['status'] in ('pass','fail'):
            require(type(c['exit_code']) is int and (c['exit_code'] == 0) == (c['status'] == 'pass'), 'inconsistent exit code')
        else:
            require(c['exit_code'] is None, 'unexpected exit code')
        if c['status'] == 'not-run':
            require(all(c[k] is None for k in ('seconds','stdout_sha256','stderr_sha256')), 'unexecuted check has evidence')
        else:
            require(type(c['seconds']) in (int,float) and math.isfinite(c['seconds']) and c['seconds'] >= 0, 'invalid duration')
            require(all(isinstance(c[k], str) and DIGEST.fullmatch(c[k]) for k in ('stdout_sha256','stderr_sha256')), 'invalid output digest')
    require(any(c['required'] for c in r['checks']), 'no required checks')
    for key, allowed in [('human_review',REVIEWS),('reported_metrics',METRICS)]:
        require(isinstance(r[key],dict) and set(r[key]) <= allowed, 'invalid observation fields')
        for k,v in r[key].items():
            require(type(v) in (int,float) and math.isfinite(v), 'invalid observation number')
            require((type(v) is int and 1 <= v <= 5) if key=='human_review' else (v >= 0 and (not k.endswith('_tokens') or type(v) is int)), 'invalid observation value')
    return r


def compare(baselines, candidates):
    require(baselines and candidates, 'both groups required')
    all_runs = [validate_run(r) for r in baselines + candidates]
    require(len({r['run_id'] for r in all_runs}) == len(all_runs), 'duplicate run ID')
    require(all(r['control'] == all_runs[0]['control'] for r in all_runs), 'unmatched task, inventory, context, model, environment, settings or checks')
    def group(runs):
        require(len({(r['variant'],r['version'],r['mode']) for r in runs}) == 1, 'each group must use one variant/version/mode')
        require(len({r['pair'] for r in runs}) == len(runs), 'duplicate pair in group')
        return {r['pair']: r for r in runs}
    b, c = group(baselines), group(candidates)
    require(set(b) == set(c), 'unmatched pairs; no dropping runs')
    require((baselines[0]['variant'],baselines[0]['version'],baselines[0]['mode']) != (candidates[0]['variant'],candidates[0]['version'],candidates[0]['mode']), 'groups must identify distinct variants')
    pairs = []
    for pair in sorted(b):
        left,right = b[pair],c[pair]
        lc,rc = ({v['id']:v for v in r['checks']} for r in (left,right))
        require({k:v['required'] for k,v in lc.items()} == {k:v['required'] for k,v in rc.items()}, 'check identities or required flags differ')
        regressions, improvements, unknown, failing = [], [], [], []
        changes = []
        for k in sorted(lc):
            a,z = lc[k]['status'],rc[k]['status']
            required = lc[k]['required']
            changes.append({'id':k,'required':required,'baseline':a,'candidate':z})
            if not required:
                continue
            if a=='pass' and z=='fail': regressions.append(k)
            if a=='fail' and z=='pass': improvements.append(k)
            if a not in ('pass','fail') or z not in ('pass','fail'): unknown.append(k)
            if z=='fail': failing.append(k)
        if not left['unchanged'] or not right['unchanged']:
            state='inconclusive'
        elif regressions and improvements:
            state='mixed'
        elif regressions:
            state='regression'
        elif unknown:
            state='inconclusive'
        elif failing:
            state='required-failures'
        elif improvements:
            state='improvement'
        else:
            state='no-required-regression-observed'
        pairs.append({'pair':pair,'status':state,'checks':changes,'regressions':regressions,'improvements':improvements,'unknown':unknown,'candidate_required_failures':failing,'artifact_delta':{k:right['artifact'][k]-left['artifact'][k] for k in ('files','bytes')},'prompt_bytes_delta':right['prompt_bytes']-left['prompt_bytes'],'human_review':{'baseline':left['human_review'],'candidate':right['human_review']},'reported_metrics':{'baseline':left['reported_metrics'],'candidate':right['reported_metrics']}})
    states = {p['status'] for p in pairs}
    overall = ('regression' if states & {'regression','mixed'} else 'inconclusive' if 'inconclusive' in states else 'required-failures' if 'required-failures' in states else 'improvement' if 'improvement' in states else 'no-required-regression-observed')
    return {'schema':SCHEMA,'kind':'paired-comparison','control':all_runs[0]['control'],'baseline':{k:baselines[0][k] for k in ('variant','version','mode')},'candidate':{k:candidates[0][k] for k in ('variant','version','mode')},'pair_count':len(pairs),'status':overall,'pairs':pairs,'limitations':['Local reports are not tamper-proof; model/inventory/context/environment and review/metrics are supplied by the operator.','No universal quality score; fewer files or tokens do not establish quality.','Passing required checks establishes only the tested behavior.']}


def write_report(result, output):
    text = json.dumps(result, indent=2, ensure_ascii=False, allow_nan=False) + '\n'
    if output:
        # Exclusive creation avoids silently replacing evidence; private mode on POSIX.
        fd = os.open(output, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
        with os.fdopen(fd, 'w', encoding='utf-8') as f:
            f.write(text)
    print(text, end='')


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    subs = parser.add_subparsers(dest='command', required=True)
    run = subs.add_parser('capture', help='snapshot deliverables and optionally execute approved checks')
    for key in ('case','workspace','prompt','variant','version','pair'):
        run.add_argument('--'+key, required=True)
    run.add_argument('--mode', choices=['Light','Full'], required=True)
    run.add_argument('--artifact', action='append', required=True, help='relative deliverable file/directory; repeat as needed')
    run.add_argument('--execute-trusted-checks', action='store_true', help='explicitly allow arbitrary local commands from the case; not sandboxed')
    run.add_argument('--review', help='optional human ratings JSON')
    run.add_argument('--metrics', help='optional operator-reported resource metrics JSON')
    run.add_argument('--output', help='new private report file outside the workspace')
    comp = subs.add_parser('compare', help='compare complete matched groups')
    comp.add_argument('--baseline', nargs='+', required=True)
    comp.add_argument('--candidate', nargs='+', required=True)
    comp.add_argument('--output')
    args = parser.parse_args(argv)
    try:
        if args.command == 'capture':
            result = capture(args)
            write_report(result,args.output)
            return 0
        result = compare([load(p) for p in args.baseline],[load(p) for p in args.candidate])
        write_report(result,args.output)
        return {'regression':1,'required-failures':1,'inconclusive':3}.get(result['status'],0)
    except Invalid as exc:
        print(f'Benchmark rejected: {exc}', file=sys.stderr)
        return 2
    except (OSError, ValueError, TypeError, KeyError, OverflowError):
        # Avoid leaking paths, command arguments or sensitive JSON in error output.
        print('Benchmark rejected: invalid input, unmatched controls, unavailable file, or output conflict. Check the benchmark contract.', file=sys.stderr)
        return 2


if __name__ == '__main__':
    sys.exit(main())
