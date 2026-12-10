"""Validate native-operation intent, a working-spec preflight and declared outcomes."""
import argparse
import json
import sys

import orchestration
import requirements
from research import array, digest, enum, ident, index, read_json, require, shape, string

ACTIONS = ('none', 'inspect', 'plan', 'execute')


def schema(data):
    require(type(data['schema']) is int and data['schema'] == 1, 'unsupported schema')


def resolve(data):
    shape(data, ('schema', 'scope', 'operation', 'intent', 'action', 'approval'))
    schema(data)
    scope = ident(data['scope'])
    requested = data['operation']
    require(requested is None or requested in ('Direct', 'Prompt'), 'invalid operation')
    intent = enum(data['intent'], ('task', 'prompt', 'standalone', 'unclear'))
    action = enum(data['action'], ACTIONS)
    approval = enum(data['approval'], ('not_required', 'pending', 'granted'))
    operation = {'task': 'Direct', 'prompt': 'Prompt', 'standalone': 'Standalone', 'unclear': None}[intent]
    ambiguous = operation is None or (requested is not None and requested != operation)
    ambiguous |= (intent == 'task' and action == 'none') or (intent != 'task' and action != 'none')
    effective = action if operation == 'Direct' and not ambiguous else 'none'
    if effective == 'execute' and approval == 'pending':
        effective = 'plan'
    return {'schema': 1, 'scope': scope, 'operation': None if ambiguous else operation,
            'requested_action': action, 'effective_action': effective,
            'approval_pending': approval == 'pending',
            'status': 'clarification_required' if ambiguous else 'resolved',
            'request_sha256': digest(data)}


def preflight(data):
    shape(data, ('schema', 'request', 'working_spec', 'criteria', 'review', 'orchestration'))
    schema(data)
    r = resolve(data['request'])
    spec = requirements.text(data['working_spec'], 300000)
    ph = digest(spec)
    criteria = index(data['criteria'], 128)
    require(criteria, 'at least one acceptance criterion required')
    for row in criteria.values():
        shape(row, ('id', 'statement'))
        string(row['statement'], 1200)
    blockers = []
    if r['status'] != 'resolved' or r['operation'] != 'Direct':
        blockers.append('not_resolved_direct_operation')
    review = data['review']
    if review is None:
        blockers.append('missing_review')
    else:
        shape(review, ('status', 'spec_sha256', 'summary'))
        require(review['spec_sha256'] == ph, 'stale working specification review')
        status = enum(review['status'], ('pass', 'fail', 'unavailable'))
        string(review['summary'], 1200)
        if status != 'pass':
            blockers.append('review:' + status)
    orch = data['orchestration']
    report = None
    if orch is not None:
        require(orch['schema'] == 2 and orch['request']['scope'] == r['scope'] and orch['prompt'] == spec,
                'orchestration scope/specification mismatch')
        report = orchestration.audit(orch)
        if report['status'] == 'blocked':
            blockers.append('orchestration:blocked')
    return {'schema': 1, 'scope': r['scope'], 'effective_action': r['effective_action'],
            'requested_action': r['requested_action'], 'approval_pending': r['approval_pending'],
            'status': 'blocked' if blockers else ('conditional_attestation' if report and report['status'] == 'conditional_attestation' else 'ready_attestation'),
            'blockers': blockers, 'spec_sha256': ph, 'preflight_sha256': digest(data),
            'criteria_ids': list(criteria), 'orchestration_status': report['status'] if report else None,
            'limitations': 'Declared host review; no execution, permission or semantic proof.'}


def outcome(data):
    shape(data, ('schema', 'preflight', 'preflight_sha256', 'performed_action', 'checks', 'summary'))
    schema(data)
    require(data['preflight_sha256'] == digest(data['preflight']), 'stale preflight receipt')
    p = preflight(data['preflight'])
    action = enum(data['performed_action'], ACTIONS)
    string(data['summary'], 1200)
    checks = index(data['checks'], 128)
    require(set(checks) <= set(p['criteria_ids']), 'unknown acceptance criterion')
    missing = []
    for key in p['criteria_ids']:
        row = checks.get(key)
        if row is None:
            missing.append(key)
            continue
        shape(row, ('id', 'status', 'evidence'))
        status = enum(row['status'], ('pass', 'fail', 'not_run', 'unavailable'))
        if status in ('pass', 'fail'):
            string(row['evidence'], 1200)
        else:
            require(row['evidence'] is None, 'unobserved check cannot claim evidence')
        if status != 'pass':
            missing.append(key)
    blockers = list(p['blockers'])
    if ACTIONS.index(action) > ACTIONS.index(p['effective_action']):
        blockers.append('action_exceeds_boundary')
    status = 'blocked' if blockers else ('incomplete' if missing or action != p['effective_action'] else 'declared_action_completed')
    return {'schema': 1, 'status': status, 'scope': p['scope'], 'performed_action': action,
            'effective_action': p['effective_action'], 'requested_action': p['requested_action'],
            'approval_pending': p['approval_pending'], 'blockers': blockers, 'unsatisfied_criteria': missing,
            'preflight_status': p['status'], 'limitations': 'Completion is a host attestation of the specified action only; not independent execution proof.'}


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('command', choices=('resolve', 'preflight', 'outcome'))
    parser.add_argument('ledger')
    args = parser.parse_args(argv)
    try:
        result = {'resolve': resolve, 'preflight': preflight, 'outcome': outcome}[args.command](read_json(args.ledger))
        print(json.dumps(result, indent=2, ensure_ascii=True, allow_nan=False))
        return 2 if result['status'] in ('clarification_required', 'blocked', 'incomplete') else 0
    except (ValueError, TypeError, KeyError, OSError, RecursionError, OverflowError, AttributeError):
        print('Invalid native operation record; see operation/ledger.md.', file=sys.stderr)
        return 1


if __name__ == '__main__':
    sys.exit(main())
