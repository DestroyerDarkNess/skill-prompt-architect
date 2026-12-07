#!/usr/bin/env python3
"""Controlled host trials, using the existing outcome benchmark. Python 3.9+."""
import argparse
import json
import math
import os
from pathlib import Path
import re
import shutil
import statistics
import sys
from types import SimpleNamespace

import benchmark as b

MAX_JSON = 8 * 1024 * 1024
MAX_TRIALS = 120
SIDES = ('baseline', 'candidate')
STATES = {'captured', 'mode-mismatch', 'host-fail', 'host-timeout', 'host-unavailable', 'invalid-artifacts', 'control-drift'}


def load(path):
    def pairs(items):
        result = {}
        for k, v in items:
            b.require(k not in result, 'duplicate JSON key')
            result[k] = v
        return result
    def invalid(_):
        raise b.Invalid('nonfinite JSON')
    with Path(path).open('rb') as f:
        raw = f.read(MAX_JSON + 1)
    b.require(len(raw) <= MAX_JSON, 'JSON size limit')
    return json.loads(raw, object_pairs_hook=pairs, parse_constant=invalid)


def digest(obj):
    return b.sha(b.canonical(obj))


def save(path, obj):
    with os.fdopen(os.open(path, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600), 'w', encoding='utf-8') as f:
        json.dump(obj, f, ensure_ascii=False, indent=2, allow_nan=False)
        f.write('\n')


def tree(root):
    """Exact clean tree, including hidden files; no links/special files or secret defaults."""
    b.require(root.is_dir() and not root.is_symlink(), 'expected clean directory')
    entries = {}
    total = 0
    for directory, dirs, files in os.walk(root, followlinks=False):
        for name in sorted(dirs + files):
            p = Path(directory) / name
            b.require(not p.is_symlink(), 'symlinks in input tree')
            b.require(name not in {'.git', '.env', '__pycache__', '.venv', 'node_modules'} and not name.endswith(('.pyc', '.sqlite3', '.sqlite', '.db')), 'input tree must be clean and non-sensitive')
            rel = p.relative_to(root).as_posix()
            b.require(len(entries) < b.MAX_FILES, 'tree file limit')
            if p.is_dir():
                entries[rel] = None
            else:
                b.require(p.is_file(), 'special file in input tree')
                b.require(total + p.stat().st_size <= b.MAX_BYTES, 'tree size limit')
                sha, size = b.file_hash(p)
                total += size
                b.require(total <= b.MAX_BYTES, 'tree size limit')
                entries[rel] = [sha, size]
    return digest(entries)


def relative(root, name):
    # Reject Windows separators/drives even on POSIX, and the workspace root itself.
    b.require(isinstance(name, str) and name not in ('', '.') and not re.search(r'[:\\]', name), 'portable relative path required')
    return b.child(root, name)


def read_spec(path):
    path = Path(path).resolve()
    spec = load(path)
    common = ('schema', 'experiment_id', 'baseline', 'candidate', 'skill_path', 'repetitions', 'cases')
    b.require(isinstance(spec, dict) and type(spec.get('schema')) is int and spec['schema'] in (1, 2), 'unsupported manifest')
    portable = spec['schema'] == 2
    b.fields(spec, common + (('execution', 'trial_kind') if portable else ('adapter',)))
    if portable:
        b.require(spec['execution'] in ('native', 'external') and spec['trial_kind'] in ('host', 'synthetic'), 'invalid portable execution')
    b.identifier(spec['experiment_id'])
    root = path.parent
    if not portable:
        adapter = spec['adapter']
        b.fields(adapter, ('script', 'timeout_seconds', 'kind', 'support_files'))
        b.require(adapter['kind'] in ('synthetic', 'host'), 'adapter kind required')
        b.require(type(adapter['timeout_seconds']) is int and 1 <= adapter['timeout_seconds'] <= 3600, 'invalid adapter timeout')
        adapter_path = relative(root, adapter['script'])
        b.require(adapter_path.is_file() and adapter_path.suffix == '.py', 'Python adapter required')
        b.require(isinstance(adapter['support_files'], list) and len(adapter['support_files']) <= 64, 'invalid support files')
        support = {}
        for name in adapter['support_files']:
            p = relative(root, name)
            b.require(p.is_file() and name not in support, 'invalid adapter support file')
            support[name] = b.file_hash(p)[0]
    relative(root, spec['skill_path'])
    b.require(type(spec['repetitions']) is int and 3 <= spec['repetitions'] <= 20, 'use 3–20 paired repetitions')
    variants = {}
    for side in SIDES:
        item = spec[side]
        b.fields(item, ('version', 'skill_dir'))
        b.identifier(item['version'])
        src = relative(root, item['skill_dir'])
        b.require((src / 'SKILL.md').is_file(), 'skill entry missing')
        fingerprint = tree(src)
        text = (src / 'SKILL.md').read_text(encoding='utf-8')
        match = re.search(r"(?m)^  version: ['\"]?([A-Za-z0-9_.+-]+)['\"]?\s*$", text.split('---', 2)[1] if text.startswith('---') else '')
        b.require(match is not None and match.group(1) == item['version'], 'release metadata does not match label')
        variants[side] = {'version': item['version'], 'skill_sha256': fingerprint}
    b.require(variants['baseline']['skill_sha256'] != variants['candidate']['skill_sha256'], 'release trees must differ')
    cases = spec['cases']
    b.require(isinstance(cases, list) and cases and len(cases)*2*spec['repetitions'] <= MAX_TRIALS, 'experiment exceeds trial limit')
    frozen_cases = []
    seen = set()
    for case in cases:
        b.fields(case, ('case', 'mode', 'fixture', 'prompt', 'artifacts'))
        b.require(case['mode'] in ('Light', 'Full'), 'use a fixed engine per release comparison')
        case_path = relative(root, case['case'])
        load(case_path)  # Reject duplicate keys and non-finite constants before the legacy parser.
        control, checks = b.case_spec(case_path)
        b.require(control['case_id'] not in seen, 'duplicate case ID')
        seen.add(control['case_id'])
        fixture = relative(root, case['fixture'])
        fixture_sha = tree(fixture)
        staged = relative(fixture, spec['skill_path'])
        prompt = relative(fixture, case['prompt'])
        if portable:
            reserved=[relative(fixture,name) for name in ('.spa-metrics.json','.spa-review.json','.spa-trace.json')]
            b.require(not any(p.is_relative_to(q) or q.is_relative_to(p) for p in (staged,prompt) for q in reserved), 'reserved telemetry path overlap')
        b.require(not staged.exists() and not prompt.exists(), 'fixture must not contain the tested skill or output prompt')
        b.require(not any((fixture/name).exists() for name in ('.spa-metrics.json','.spa-review.json','.spa-trace.json')), 'fixture cannot seed telemetry')
        artifacts = case['artifacts']
        b.require(isinstance(artifacts, list) and 0 < len(artifacts) <= 64 and all(isinstance(x, str) for x in artifacts), 'artifact paths required')
        b.require(len(set(artifacts)) == len(artifacts), 'duplicate artifact path')
        for name in artifacts:
            p = relative(fixture, name)
            b.require(not p.is_relative_to(staged) and not staged.is_relative_to(p), 'do not benchmark the staged skill itself')
            if portable:
                b.require(not any(p.is_relative_to(q) or q.is_relative_to(p) for q in reserved), 'reserved telemetry artifact overlap')
        b.require(not prompt.is_relative_to(staged) and not staged.is_relative_to(prompt), 'prompt overlaps skill')
        frozen_cases.append({'case_id':control['case_id'], 'mode':case['mode'], 'control':control, 'fixture_sha256':fixture_sha, 'checks': [{'id': c['id'], 'required': c['required']} for c in checks]})
    slots = []
    # Alternating AB/BA within each case; alternate first order across cases as well.
    for index, case in enumerate(frozen_cases):
        for n in range(1, spec['repetitions']+1):
            order = SIDES if (index+n)%2 else SIDES[::-1]
            for side in order:
                slots.append({'slot':f'slot-{len(slots)+1:03}', 'case_id':case['case_id'], 'pair':f'trial-{n:02}', 'side':side})
    plan = {'schema':spec['schema'], 'kind':'host-experiment-plan', 'experiment_id':spec['experiment_id'], 'manifest_sha256':digest(spec), 'variants':variants, 'cases':frozen_cases, 'slots':slots}
    if portable:
        plan.update(execution=spec['execution'], trial_kind=spec['trial_kind'])
    else:
        plan.update(adapter_kind=adapter['kind'], adapter_sha256=b.file_hash(adapter_path)[0], adapter_support_sha256=digest(support))
    plan['plan_sha256'] = digest(plan)
    return spec, plan, root


def validate_plan(plan):
    common = ('schema','kind','experiment_id','manifest_sha256','variants','cases','slots','plan_sha256')
    b.require(isinstance(plan,dict) and type(plan.get('schema')) is int and plan['schema'] in (1,2), 'invalid plan schema')
    portable = plan['schema']==2
    b.fields(plan, common + (('execution','trial_kind') if portable else ('adapter_kind','adapter_sha256','adapter_support_sha256')))
    b.require(plan['kind']=='host-experiment-plan' and plan['plan_sha256']==digest({k:v for k,v in plan.items() if k!='plan_sha256'}), 'plan fingerprint mismatch')
    b.require(isinstance(plan['slots'], list) and 0 < len(plan['slots']) <= MAX_TRIALS, 'invalid slots')
    if portable:
        b.require(plan['execution'] in ('native','external') and plan['trial_kind'] in ('synthetic','host'), 'invalid portable execution')
    else:
        b.require(plan['adapter_kind'] in ('synthetic','host'), 'invalid adapter kind')
    b.fields(plan['variants'], SIDES)
    for variant in plan['variants'].values():
        b.fields(variant, ('version','skill_sha256'))
        b.identifier(variant['version'])
        b.require(bool(b.DIGEST.fullmatch(variant['skill_sha256'])), 'invalid release hash')
    b.require(isinstance(plan['cases'],list) and plan['cases'], 'invalid cases')
    for c in plan['cases']:
        b.fields(c, ('case_id','mode','control','fixture_sha256','checks'))
        b.identifier(c['case_id'])
        b.require(c['mode'] in ('Light','Full') and c['control']['case_id']==c['case_id'] and isinstance(c['fixture_sha256'],str) and b.DIGEST.fullmatch(c['fixture_sha256']), 'invalid frozen case')
        b.require(isinstance(c['checks'],list) and 0<len(c['checks'])<=64, 'invalid frozen checks')
        for check in c['checks']:
            b.fields(check, ('id','required')); b.identifier(check['id']); b.require(type(check['required']) is bool, 'invalid required flag')
        b.require(len({x['id'] for x in c['checks']})==len(c['checks']) and any(x['required'] for x in c['checks']), 'invalid frozen check identities')
    cases = {c['case_id']:c for c in plan['cases']}
    b.require(cases and len(cases)==len(plan['cases']), 'invalid cases')
    pairs = {}
    for n, slot in enumerate(plan['slots'], 1):
        b.fields(slot, ('slot','case_id','pair','side'))
        b.require(slot['slot']==f'slot-{n:03}' and slot['case_id'] in cases and slot['side'] in SIDES, 'invalid slot')
        b.identifier(slot['pair'])
        key = (slot['case_id'],slot['pair'])
        sides = pairs.setdefault(key,set())
        b.require(slot['side'] not in sides, 'duplicate scheduled side')
        sides.add(slot['side'])
    b.require(all(s==set(SIDES) for s in pairs.values()) and all(sum(k[0]==c for k in pairs)>=3 for c in cases), 'incomplete schedule')
    return plan


def controls_match(path, plan):
    try:
        return read_spec(path)[1] == plan
    except (OSError, ValueError, TypeError, KeyError, OverflowError, IndexError):
        return False


def staged_match(staged, expected):
    try:
        return tree(staged) == expected
    except (OSError, ValueError):
        return False


def trace(path, staged):
    if not path.exists():
        return None
    data = load(path)
    b.fields(data, (), ('resolved_mode','loaded_files'))
    result = {}
    if 'resolved_mode' in data:
        b.require(data['resolved_mode'] in ('Light','Full'), 'invalid resolved mode')
        result['resolved_mode'] = data['resolved_mode']
    if 'loaded_files' in data:
        files = data['loaded_files']
        b.require(isinstance(files,list) and len(files)<=512 and all(isinstance(x,str) for x in files) and len(files)==len(set(files)), 'invalid loaded file list')
        result['loaded_files'] = {name:b.file_hash(relative(staged,name))[0] for name in files}
    return result


def run(path, approved, output):
    spec, plan, root = read_spec(path)
    b.require(plan == validate_plan(approved), 'controls changed since approval')
    b.require(plan['schema']==1, 'use prepare/collect for native or external trials')
    dest = Path(output).resolve()
    sources = [relative(root,spec[s]['skill_dir']) for s in SIDES] + [relative(root,c['fixture']) for c in spec['cases']]
    b.require(not any(dest.is_relative_to(p) for p in sources), 'output overlaps an input tree')
    dest.mkdir(mode=0o700, parents=False, exist_ok=False)
    save(dest/'plan.json',plan)
    for slot in plan['slots']:
        case_idx = next(i for i,c in enumerate(plan['cases']) if c['case_id']==slot['case_id'])
        case, frozen = spec['cases'][case_idx], plan['cases'][case_idx]
        record = {'schema':1,'kind':'host-trial','plan_sha256':plan['plan_sha256'],'slot':slot,'host':None,'outcome':None,'trace':None,'status':'control-drift'}
        # Re-read before every invocation; changed controls stop the schedule, not just one side.
        if not controls_match(path,plan):
            save(dest/(slot['slot']+'.json'),record)
            break
        workspace = dest/slot['slot']
        shutil.copytree(relative(root,case['fixture']),workspace)
        if not staged_match(workspace,frozen['fixture_sha256']):
            save(dest/(slot['slot']+'.json'),record)
            break
        staged = relative(workspace,spec['skill_path'])
        staged.parent.mkdir(parents=True,exist_ok=True)
        shutil.copytree(relative(root,spec[slot['side']]['skill_dir']),staged)
        if not staged_match(staged,plan['variants'][slot['side']]['skill_sha256']):
            save(dest/(slot['slot']+'.json'),record)
            break
        case_path = relative(root,case['case'])
        case_data = load(case_path)
        prompt = relative(workspace,case['prompt'])
        # Adapter inherits the operator environment; neither this nor a fresh directory is a sandbox.
        env = dict(os.environ, SPA_WORKSPACE=str(workspace), SPA_SKILL_DIR=str(staged),
                   SPA_TASK_FILE=str(relative(case_path.parent,case_data['task_file'])),
                   SPA_SETTINGS_FILE=str(relative(case_path.parent,case_data['settings_file'])),
                   SPA_MODE=case['mode'], SPA_PROMPT_FILE=str(prompt),
                   SPA_METRICS_FILE=str(workspace/'.spa-metrics.json'), SPA_REVIEW_FILE=str(workspace/'.spa-review.json'), SPA_TRACE_FILE=str(workspace/'.spa-trace.json'))
        env.pop('PYTHONPATH',None)
        env['PYTHONDONTWRITEBYTECODE']='1'
        record['host'] = invoke_adapter(relative(root,spec['adapter']['script']), workspace, env, spec['adapter']['timeout_seconds'])
        host_state = record['host']['status']
        record['status'] = {'fail':'host-fail','timeout':'host-timeout','unavailable':'host-unavailable','pass':'invalid-artifacts'}[host_state]
        try:
            if not controls_match(path,plan) or not staged_match(staged,plan['variants'][slot['side']]['skill_sha256']):
                record['status']='control-drift'
            elif host_state=='pass':
                record['trace'] = trace(relative(workspace,'.spa-trace.json'),staged)
                if record['trace'] and record['trace'].get('resolved_mode',case['mode']) != case['mode']:
                    record['status']='mode-mismatch'
                    save(dest/(slot['slot']+'.json'),record)
                    continue
                metrics = relative(workspace,'.spa-metrics.json')
                review = relative(workspace,'.spa-review.json')
                # Never allow the adapter to supply its own acceptance outcome. Run frozen checks ourselves.
                if metrics.exists(): load(metrics)
                if review.exists(): load(review)
                outcome = b.capture(SimpleNamespace(case=case_path,workspace=workspace,prompt=relative(workspace,case['prompt']),artifact=case['artifacts'],review=review if review.exists() else None,metrics=metrics if metrics.exists() else None,variant=slot['side'],pair=slot['pair'],version=plan['variants'][slot['side']]['version'],mode=case['mode'],output=None,execute_trusted_checks=True))
                b.validate_run(outcome)
                if not controls_match(path,plan) or not staged_match(staged,plan['variants'][slot['side']]['skill_sha256']) or outcome['control']!=frozen['control']:
                    record['status']='control-drift'
                else:
                    record['outcome']=outcome
                    record['status']='captured'
        except (OSError,ValueError,TypeError,KeyError,OverflowError):
            # A zero host exit is not proof of a deliverable or of passing acceptance.
            if record['status']=='captured': record['status']='invalid-artifacts'; record['outcome']=None
        save(dest/(slot['slot']+'.json'),record)
        if record['status']=='control-drift': break
    return audit(dest)


def invoke_adapter(script, workspace, env, timeout):
    import subprocess
    import tempfile
    import time
    start = time.monotonic()
    result = {'status':'unavailable','exit_code':None,'seconds':None,'stdout_sha256':None,'stderr_sha256':None}
    with tempfile.TemporaryFile() as out, tempfile.TemporaryFile() as err:
        try:
            with subprocess.Popen([sys.executable,str(script)],cwd=workspace,env=env,stdin=subprocess.DEVNULL,stdout=out,stderr=err,shell=False,start_new_session=(os.name=='posix')) as proc:
                try:
                    proc.wait(timeout=timeout)
                    result['exit_code']=proc.returncode
                    result['status']='pass' if proc.returncode==0 else 'fail'
                except (subprocess.TimeoutExpired, KeyboardInterrupt) as exc:
                    if os.name=='posix':
                        import signal
                        try: os.killpg(proc.pid,signal.SIGKILL)
                        except ProcessLookupError: pass
                    else: proc.kill()
                    proc.wait()
                    if isinstance(exc,KeyboardInterrupt): raise
                    result['status']='timeout'
        except OSError:
            pass
        result['seconds']=round(time.monotonic()-start,6)
        for stream,key in ((out,'stdout_sha256'),(err,'stderr_sha256')):
            import hashlib
            h=hashlib.sha256(); stream.seek(0)
            for chunk in iter(lambda:stream.read(65536),b''): h.update(chunk)
            result[key]=h.hexdigest()
    return result


def validate_trial(record, plan, slot):
    portable=plan['schema']==2
    common=('schema','kind','plan_sha256','slot','host','outcome','trace','status')
    b.fields(record, common + (('receipt',) if portable else ()))
    b.require(record['schema']==plan['schema'] and record['kind']=='host-trial' and record['plan_sha256']==plan['plan_sha256'] and record['slot']==slot and record['status'] in STATES, 'trial identity mismatch')
    host = record['host']
    if portable:
        b.require(host is None, 'portable trial cannot fabricate adapter telemetry')
        from host_protocol import validate_receipt
        validate_receipt(record['receipt'],plan,slot)
        b.require(record['status']!='captured' or record['receipt']['controls_confirmed'], 'captured trial requires confirmed controls')
    if host is not None:
        b.fields(host, ('status','exit_code','seconds','stdout_sha256','stderr_sha256'))
        b.require(host['status'] in ('pass','fail','timeout','unavailable'), 'invalid host state')
        b.require(type(host['seconds']) in (float,int) and math.isfinite(host['seconds']) and host['seconds']>=0, 'invalid host duration')
        b.require(all(isinstance(host[k],str) and b.DIGEST.fullmatch(host[k]) for k in ('stdout_sha256','stderr_sha256')), 'invalid host output digest')
        if host['status'] in ('pass','fail'):
            b.require(type(host['exit_code']) is int and (host['exit_code']==0)==(host['status']=='pass'), 'invalid host exit')
        else: b.require(host['exit_code'] is None, 'invalid host exit')
    expected = {'mode-mismatch':'pass','captured':'pass','invalid-artifacts':'pass','host-fail':'fail','host-timeout':'timeout','host-unavailable':'unavailable'}
    if record['status'] in expected:
        state=record['receipt']['status'] if portable else host['status'] if host else None
        b.require(state==expected[record['status']], 'host state does not match trial')
    info=record['trace']
    case=next(c for c in plan['cases'] if c['case_id']==slot['case_id'])
    if info is not None:
        b.fields(info, (), ('resolved_mode','loaded_files'))
        if 'resolved_mode' in info: b.require(info['resolved_mode'] in ('Light','Full'), 'invalid trace mode')
        if 'loaded_files' in info:
            b.require(isinstance(info['loaded_files'],dict) and len(info['loaded_files'])<=512 and all(isinstance(k,str) and k and not Path(k).is_absolute() and '..' not in Path(k).parts and isinstance(v,str) and b.DIGEST.fullmatch(v) for k,v in info['loaded_files'].items()), 'invalid trace digests')
    mismatch=info is not None and info.get('resolved_mode',case['mode'])!=case['mode']
    b.require((record['status']=='mode-mismatch') == mismatch, 'inconsistent mode trace')
    if record['status']=='captured':
        r=b.validate_run(record['outcome'])
        case=next(c for c in plan['cases'] if c['case_id']==slot['case_id'])
        b.require(r['control']==case['control'] and r['mode']==case['mode'] and r['variant']==slot['side'] and r['version']==plan['variants'][slot['side']]['version'] and r['pair']==slot['pair'], 'outcome does not match frozen slot')
        b.require([{'id':c['id'],'required':c['required']} for c in r['checks']]==case['checks'], 'outcome checks differ from plan')
    else: b.require(record['outcome'] is None, 'failed trial cannot contain outcome')
    return record


def audit(directory):
    root=Path(directory).resolve()
    plan=validate_plan(load(root/'plan.json'))
    records={}
    expected_files={s['slot']+'.json' for s in plan['slots']}
    b.require({p.name for p in root.glob('slot-*.json') if not (plan['schema']==2 and p.name.endswith('.ticket.json'))} <= expected_files, 'unexpected trial record')
    if plan['schema']==2:
        from host_protocol import validate_ticket
        b.require({p.name for p in root.glob('slot-*.ticket.json')} <= {s['slot']+'.ticket.json' for s in plan['slots']}, 'unexpected ticket')
        for slot in plan['slots']:
            t=relative(root,slot['slot']+'.ticket.json')
            if t.exists(): validate_ticket(load(t),plan,slot)
    for slot in plan['slots']:
        p=root/(slot['slot']+'.json')
        if p.exists():
            records[slot['slot']]=validate_trial(load(p),plan,slot)
            if plan['schema']==2:
                from host_protocol import validate_receipt
                validate_receipt(records[slot['slot']]['receipt'],plan,slot,load(relative(root,slot['slot']+'.ticket.json')))
    if plan['schema']==2:
        sessions=[r['receipt']['session_id'] for r in records.values() if r['receipt']['session_id'] is not None]
        b.require(len(sessions)==len(set(sessions)), 'duplicate declared session identity')
    ids=[r['outcome']['run_id'] for r in records.values() if r['outcome']]
    b.require(len(ids)==len(set(ids)), 'duplicate outcome ID')
    results=[]
    for case in plan['cases']:
        slots=[s for s in plan['slots'] if s['case_id']==case['case_id']]
        pairs={}
        for s in slots: pairs.setdefault(s['pair'],{})[s['side']]=records.get(s['slot'])
        left=[]; right=[]; missing=[]; attempts=[]
        metrics={k:[] for k in sorted(b.METRICS | {'host_wall_seconds','prompt_bytes'})}
        for pair, group in pairs.items():
            a,z=(group[k] for k in SIDES)
            attempts.append({'pair':pair, **{k:(group[k]['status'] if group[k] else 'missing') for k in SIDES}, 'trace':{k:(group[k]['trace'] if group[k] else None) for k in SIDES}})
            if not a or not z or not a['outcome'] or not z['outcome']:
                missing.append(pair); continue
            x,y=a['outcome'],z['outcome']; left.append(x); right.append(y)
            if not x['unchanged'] or not y['unchanged']: continue
            for key in metrics:
                if key=='host_wall_seconds': u,v=(a['host']['seconds'] if a['host'] else None),(z['host']['seconds'] if z['host'] else None)
                elif key=='prompt_bytes': u,v=x[key],y[key]
                else: u,v=x['reported_metrics'].get(key),y['reported_metrics'].get(key)
                if u is not None and v is not None: metrics[key].append(v-u)
        comparison=b.compare(left,right) if left else None
        observed=comparison['status'] if comparison else 'inconclusive'
        # Never hide a known regression; incomplete attempts otherwise block a success verdict.
        status=observed if observed in ('regression','required-failures') else 'inconclusive' if missing else observed
        results.append({'case_id':case['case_id'],'mode':case['mode'],'status':status,'planned_pairs':len(pairs),'captured_pairs':len(left),'incomplete_pairs':missing,'attempts':attempts,'comparison':comparison,'paired_metric_deltas':{k:{'pairs':len(v),'median':statistics.median(v) if v else None} for k,v in metrics.items()}})
    states={r['status'] for r in results}
    status=next(s for s in ('regression','required-failures','inconclusive','improvement','no-required-regression-observed') if s in states)
    report = {'schema':plan['schema'],'kind':'host-experiment-report','plan_sha256':plan['plan_sha256'],'adapter_kind':plan.get('adapter_kind'),'status':status,'planned_attempts':len(plan['slots']),'recorded_attempts':len(records),'cases':results,'limitations':['Synthetic adapters do not establish LLM behavior. Host adapters are operator-declared, not proof of model identity or isolation.','Fresh workspaces are not security sandboxes; global host state and child processes require operator isolation.','Metrics are matched observed/adapter-reported values, not estimated tokens or universal quality scores.','Reports are local editable attestations; no automatic learning or release promotion.']}
    if plan['schema']==2:
        report.update(execution=plan['execution'],trial_kind=plan['trial_kind'])
        report['limitations'].append('Portable receipts attest to host/session identity and controls; they do not prove actual isolation or model execution. No adapter wall time is measured.')
    return report


def main(argv=None):
    parser=argparse.ArgumentParser(description=__doc__)
    sub=parser.add_subparsers(dest='command',required=True)
    p=sub.add_parser('plan'); p.add_argument('manifest'); p.add_argument('--output',required=True)
    p=sub.add_parser('run'); p.add_argument('manifest'); p.add_argument('--plan',required=True); p.add_argument('--output-dir',required=True); p.add_argument('--execute-trusted-host-and-checks',action='store_true')
    p=sub.add_parser('audit'); p.add_argument('directory'); p.add_argument('--output')
    p=sub.add_parser('prepare'); p.add_argument('manifest'); p.add_argument('--plan',required=True); p.add_argument('--output-dir',required=True)
    p=sub.add_parser('collect'); p.add_argument('manifest'); p.add_argument('--directory',required=True); p.add_argument('--receipt',required=True); p.add_argument('--artifacts-dir'); p.add_argument('--execute-trusted-checks',action='store_true')
    p=sub.add_parser('capabilities'); p.add_argument('observations')
    args=parser.parse_args(argv)
    try:
        if args.command=='plan':
            _,result,_=read_spec(args.manifest); save(args.output,result); code=0
        elif args.command=='run':
            b.require(args.execute_trusted_host_and_checks,'explicit authorization flag required')
            result=run(args.manifest,load(args.plan),args.output_dir); save(Path(args.output_dir)/'report.json',result); code={'regression':1,'required-failures':1,'inconclusive':3}.get(result['status'],0)
        elif args.command=='prepare':
            from host_protocol import prepare
            result=prepare(args.manifest,load(args.plan),args.output_dir); code=0
        elif args.command=='collect':
            from host_protocol import collect
            result=collect(args.manifest,args.directory,load(args.receipt),args.artifacts_dir,args.execute_trusted_checks); code=0 if result['status']=='captured' else 3
        elif args.command=='capabilities':
            from host_protocol import capabilities
            result=capabilities(load(args.observations)); code=0
        else:
            result=audit(args.directory); code={'regression':1,'required-failures':1,'inconclusive':3}.get(result['status'],0)
            if args.output: save(args.output,result)
        print(json.dumps(result,indent=2,ensure_ascii=False,allow_nan=False)); return code
    except (OSError,ValueError,TypeError,KeyError,OverflowError,StopIteration,IndexError):
        print('Behavioral evaluation rejected: invalid or changed controls, unavailable files, or output conflict. Inspect the contract and private workspace.',file=sys.stderr); return 2


if __name__=='__main__':
    sys.exit(main())
