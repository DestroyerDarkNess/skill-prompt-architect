"""Host-neutral trial handoff: no host command, SDK, discovery path or adapter required.

The host/operator supplies attestations. Only the evaluator executes frozen,
explicitly authorized independent checks. All state is local and editable.
"""
from pathlib import Path
import shutil
from types import SimpleNamespace
import uuid

import benchmark as b
import behavior as h

TELEMETRY = ('.spa-metrics.json', '.spa-review.json', '.spa-trace.json')
CAPABILITIES = (
    'skill_discovery', 'skill_loading', 'file_read', 'file_write', 'terminal',
    'web_research', 'subagents', 'telemetry', 'independent_sessions',
    'model_identification', 'artifact_export', 'trusted_adapter',
)


def capabilities(data):
    """Validate actual host observations, never infer capabilities from a brand."""
    b.fields(data, ('schema', 'observations'))
    b.require(type(data['schema']) is int and data['schema'] == 1, 'invalid capability schema')
    b.require(isinstance(data['observations'], dict) and set(data['observations']) <= set(CAPABILITIES), 'unknown capability')
    result = {}
    for key in CAPABILITIES:
        item = data['observations'].get(key, {'status': 'unknown'})
        b.fields(item, ('status',), ('evidence',))
        b.require(item['status'] in ('available', 'unavailable', 'unknown'), 'invalid capability state')
        evidence = item.get('evidence')
        b.require(evidence is None or isinstance(evidence, str) and 0 < len(evidence.strip()) <= 300, 'invalid capability evidence')
        b.require(item['status'] == 'unknown' or evidence is not None, 'observed capability needs evidence')
        result[key] = dict(item)
    def available(*keys):
        return all(result[k]['status'] == 'available' for k in keys)
    native = available('skill_loading', 'file_read', 'file_write', 'independent_sessions')
    external = available('artifact_export', 'skill_loading', 'independent_sessions')
    adapter = available('trusted_adapter')
    return {'schema': 1, 'kind': 'host-capability-assessment', 'observations': result,
            'suggested_transport': 'native' if native else 'external' if external else 'adapter' if adapter else 'undetermined',
            'local_checks_available_on_host': available('terminal'),
            'limitations': ['Declared observations only; no host APIs are probed by this script.',
                            'A different evaluator may run checks. Transport selection is advisory, not authorization.',
                            'Exact skill revision, independent sessions and actual controls require operator verification.']}


def case_for(plan, slot):
    return next(c for c in plan['cases'] if c['case_id'] == slot['case_id'])


def ticket_payload(plan, slot, nonce, workspace_sha256):
    case = case_for(plan, slot)
    return {'schema': 1, 'kind': 'portable-trial-ticket', 'plan_sha256': plan['plan_sha256'],
            'slot': slot, 'nonce': nonce, 'execution': plan['execution'], 'trial_kind': plan['trial_kind'],
            'mode': case['mode'], 'control_sha256': h.digest(case['control']),
            'skill_sha256': plan['variants'][slot['side']]['skill_sha256'],
            'version': plan['variants'][slot['side']]['version'], 'fixture_sha256': case['fixture_sha256'],
            'agent': case['control']['agent'], 'model': case['control']['model'],
            'prepared_workspace_sha256': workspace_sha256}


def validate_ticket(ticket, plan, slot):
    b.require(isinstance(ticket, dict), 'invalid ticket')
    nonce = b.identifier(ticket['nonce'])
    workspace_sha256 = ticket['prepared_workspace_sha256']
    b.require(isinstance(workspace_sha256, str) and b.DIGEST.fullmatch(workspace_sha256), 'invalid workspace fingerprint')
    expected = ticket_payload(plan, slot, nonce, workspace_sha256)
    expected['ticket_sha256'] = h.digest(expected)
    b.require(ticket == expected, 'ticket mismatch')
    return ticket


def validate_receipt(receipt, plan, slot, ticket=None):
    b.fields(receipt, ('schema', 'kind', 'ticket_sha256', 'plan_sha256', 'slot', 'control_sha256',
                       'skill_sha256', 'mode', 'agent', 'model', 'session_id', 'status', 'basis',
                       'controls_confirmed'), ('evidence_sha256',))
    case = case_for(plan, slot)
    b.require(type(receipt['schema']) is int and receipt['schema'] == 1 and receipt['kind'] == 'portable-trial-receipt', 'invalid receipt')
    b.require(receipt['plan_sha256'] == plan['plan_sha256'] and receipt['slot'] == slot and
              receipt['control_sha256'] == h.digest(case['control']) and
              receipt['skill_sha256'] == plan['variants'][slot['side']]['skill_sha256'] and
              receipt['mode'] == case['mode'] and receipt['agent'] == case['control']['agent'] and
              receipt['model'] == case['control']['model'], 'receipt does not match frozen controls')
    b.require(isinstance(receipt['ticket_sha256'], str) and b.DIGEST.fullmatch(receipt['ticket_sha256']), 'invalid ticket hash')
    if ticket is not None:
        b.require(receipt['ticket_sha256'] == validate_ticket(ticket, plan, slot)['ticket_sha256'], 'receipt belongs to another ticket')
    b.require(receipt['status'] in ('pass', 'fail', 'timeout', 'unavailable'), 'invalid host status')
    b.require(receipt['basis'] in ('operator-attested', 'host-observed'), 'invalid receipt basis')
    b.require(type(receipt['controls_confirmed']) is bool, 'invalid control attestation')
    if receipt['session_id'] is not None:
        b.identifier(receipt['session_id'])
    b.require(receipt['status'] != 'pass' or receipt['session_id'] is not None, 'successful attempt requires session alias')
    if 'evidence_sha256' in receipt:
        b.require(isinstance(receipt['evidence_sha256'], str) and b.DIGEST.fullmatch(receipt['evidence_sha256']), 'invalid evidence digest')
    b.require(receipt['basis'] != 'host-observed' or 'evidence_sha256' in receipt, 'host-observed requires evidence digest')
    return receipt


def receipt_template(ticket):
    fields = ('ticket_sha256', 'plan_sha256', 'slot', 'control_sha256', 'skill_sha256', 'mode', 'agent', 'model')
    return {'schema': 1, 'kind': 'portable-trial-receipt', **{key: ticket[key] for key in fields},
            'session_id': None, 'status': 'unavailable', 'basis': 'operator-attested', 'controls_confirmed': False}


def next_slot(dest, plan):
    # Validate completed records (and detect duplicate session aliases) before issuing another ticket.
    h.audit(dest)
    for i, slot in enumerate(plan['slots']):
        if not (dest / (slot['slot'] + '.json')).exists():
            b.require(not any((dest / (later['slot'] + suffix)).exists() for later in plan['slots'][i+1:] for suffix in ('.json', '.ticket.json')), 'earlier attempt missing; audit rather than overwrite history')
            return slot
        record = h.load(dest / (slot['slot'] + '.json'))
        b.require(record['status'] != 'control-drift', 'control drift stops experiment')
    return None


def prepare(manifest, approved, output):
    spec, plan, root = h.read_spec(manifest)
    b.require(plan['schema'] == 2 and plan == h.validate_plan(approved), 'portable controls changed since approval')
    dest = Path(output).resolve()
    sources = [h.relative(root, spec[s]['skill_dir']) for s in h.SIDES] + [h.relative(root, c['fixture']) for c in spec['cases']]
    b.require(not any(dest.is_relative_to(p) for p in sources), 'output overlaps input tree')
    if not dest.exists():
        dest.mkdir(mode=0o700, parents=False, exist_ok=False)
        h.save(dest / 'plan.json', plan)
    b.require(h.load(dest / 'plan.json') == plan, 'run belongs to another plan')
    slot = next_slot(dest, plan)
    if slot is None:
        return {'status': 'complete', 'planned_attempts': len(plan['slots'])}
    index = next(i for i, c in enumerate(plan['cases']) if c['case_id'] == slot['case_id'])
    case, frozen = spec['cases'][index], plan['cases'][index]
    workspace = h.relative(dest, slot['slot'])
    ticket_path = h.relative(dest, slot['slot'] + '.ticket.json')
    staged = h.relative(workspace, spec['skill_path'])
    if ticket_path.exists():
        ticket = validate_ticket(h.load(ticket_path), plan, slot)
        b.require(workspace.is_dir(), 'prepared workspace missing')
        b.require(h.staged_match(staged, ticket['skill_sha256']), 'staged skill changed')
    else:
        b.require(not workspace.exists(), 'orphan workspace: inspect, do not overwrite')
        shutil.copytree(h.relative(root, case['fixture']), workspace)
        b.require(h.staged_match(workspace, frozen['fixture_sha256']), 'fixture changed')
        staged.parent.mkdir(parents=True, exist_ok=True)
        shutil.copytree(h.relative(root, spec[slot['side']]['skill_dir']), staged)
        b.require(h.staged_match(staged, plan['variants'][slot['side']]['skill_sha256']), 'release changed')
        b.require(h.controls_match(manifest, plan), 'controls changed during preparation')
        ticket = ticket_payload(plan, slot, uuid.uuid4().hex, h.tree(workspace))
        ticket['ticket_sha256'] = h.digest(ticket)
        h.save(ticket_path, ticket)
    case_path = h.relative(root, case['case'])
    data = h.load(case_path)
    return {'status': 'prepared', 'ticket': ticket, 'receipt_template': receipt_template(ticket),
            'workspace': str(workspace), 'skill_dir': str(staged),
            'task_file': str(h.relative(case_path.parent, data['task_file'])),
            'settings_file': str(h.relative(case_path.parent, data['settings_file'])),
            'prompt': case['prompt'], 'artifacts': case['artifacts'], 'telemetry_files': list(TELEMETRY)}


def import_artifacts(source, workspace, case):
    """Copy only frozen deliverables from a clean export; never execute an importer."""
    source = Path(source)
    b.require(not source.is_symlink(), 'export root is a link')
    source = source.resolve()
    b.require(not source.is_relative_to(workspace.parent) and not workspace.is_relative_to(source), 'export overlaps run')
    h.tree(source)  # bounds, no symlinks, caches, secrets or special files
    names = set(case['artifacts']) | {case['prompt']} | {n for n in TELEMETRY if (source / n).exists()}
    # A containing directory already includes its selected descendants.
    names = sorted(names, key=lambda n: (len(Path(n).parts), n))
    selected = []
    for name in names:
        if any(Path(name).is_relative_to(Path(parent)) for parent in selected):
            continue
        src = h.relative(source, name)
        b.require(src.exists(), 'export deliverable missing')
        selected.append(name)
    before = h.tree(source)
    for name in selected:
        src, dst = h.relative(source, name), h.relative(workspace, name)
        dst.parent.mkdir(parents=True, exist_ok=True)
        # Only the disposable workspace is modified. No source tree is removed.
        if dst.is_dir():
            shutil.rmtree(dst)
        elif dst.exists():
            dst.unlink()
        if src.is_dir():
            shutil.copytree(src, dst)
            b.require(h.tree(src) == h.tree(dst), 'copied directory mismatch')
        else:
            shutil.copy2(src, dst)
            b.require(b.file_hash(src) == b.file_hash(dst), 'copied file mismatch')
    b.require(before == h.tree(source), 'export changed during import')


def collect(manifest, directory, receipt, artifacts_dir=None, authorized=False):
    dest = Path(directory).resolve()
    plan = h.validate_plan(h.load(dest / 'plan.json'))
    b.require(plan['schema'] == 2, 'portable plan required')
    slot = next_slot(dest, plan)
    b.require(slot is not None, 'experiment already complete')
    ticket = validate_ticket(h.load(h.relative(dest, slot['slot'] + '.ticket.json')), plan, slot)
    validate_receipt(receipt, plan, slot, ticket)
    if receipt['session_id'] is not None:
        for p in dest.glob('slot-*.json'):
            if p.name.endswith('.ticket.json'):
                continue
            b.require(h.load(p)['receipt']['session_id'] != receipt['session_id'], 'session alias already used')
    b.require(receipt['status'] != 'pass' or not receipt['controls_confirmed'] or authorized, 'authorize independent checks explicitly')
    b.require(plan['execution'] == 'external' or artifacts_dir is None, 'native trials do not import artifacts')
    b.require(receipt['status'] != 'pass' or not receipt['controls_confirmed'] or plan['execution'] != 'external' or artifacts_dir is not None, 'external trial needs clean export')
    record = {'schema': 2, 'kind': 'host-trial', 'plan_sha256': plan['plan_sha256'], 'slot': slot,
              'host': None, 'outcome': None, 'trace': None, 'receipt': receipt, 'status': 'control-drift'}
    if h.controls_match(manifest, plan):
        spec, _, root = h.read_spec(manifest)
        index = next(i for i, c in enumerate(plan['cases']) if c['case_id'] == slot['case_id'])
        case, frozen = spec['cases'][index], plan['cases'][index]
        workspace = h.relative(dest, slot['slot'])
        staged = h.relative(workspace, spec['skill_path'])
        external_clean = plan['execution'] != 'external' or h.staged_match(workspace, ticket['prepared_workspace_sha256'])
        if h.staged_match(staged, ticket['skill_sha256']) and external_clean and (receipt['controls_confirmed'] or receipt['status'] != 'pass'):
            record['status'] = {'pass': 'invalid-artifacts', 'fail': 'host-fail', 'timeout': 'host-timeout', 'unavailable': 'host-unavailable'}[receipt['status']]
            if receipt['status'] == 'pass':
                try:
                    if artifacts_dir is not None:
                        import_artifacts(artifacts_dir, workspace, case)
                    record['trace'] = h.trace(h.relative(workspace, TELEMETRY[2]), staged)
                    if record['trace'] and record['trace'].get('resolved_mode', case['mode']) != case['mode']:
                        record['status'] = 'mode-mismatch'
                    else:
                        metrics, review = (h.relative(workspace, name) for name in TELEMETRY[:2])
                        for p in (metrics, review):
                            if p.exists(): h.load(p)
                        outcome = b.capture(SimpleNamespace(case=h.relative(root, case['case']), workspace=workspace,
                            prompt=h.relative(workspace, case['prompt']), artifact=case['artifacts'],
                            review=review if review.exists() else None, metrics=metrics if metrics.exists() else None,
                            variant=slot['side'], pair=slot['pair'], version=ticket['version'], mode=case['mode'],
                            output=None, execute_trusted_checks=True))
                        b.validate_run(outcome)
                        if not h.controls_match(manifest, plan) or not h.staged_match(staged, ticket['skill_sha256']) or outcome['control'] != frozen['control']:
                            record['status'] = 'control-drift'
                        else:
                            record.update(status='captured', outcome=outcome)
                except (OSError, ValueError, TypeError, KeyError, OverflowError):
                    record.update(status='invalid-artifacts', outcome=None, trace=None)
    h.validate_trial(record, plan, slot)
    h.save(dest / (slot['slot'] + '.json'), record)
    return record
