"""Resolve a project lifecycle and audit a scope-bound final prompt (host attestations)."""
import argparse
import json
import sys

from research import array, digest, enum, ident, read_json, require, shape, string
from requirements import text

LIFECYCLES = ('Greenfield', 'Brownfield', 'Hybrid')
OBLIGATIONS = {
    'Greenfield': ('scope_and_contracts', 'architecture_and_acceptance'),
    'Brownfield': ('inspect_existing', 'baseline_and_reproduce', 'preserve_contracts',
                   'impact_and_incremental_change', 'regression_and_recovery'),
    'Hybrid': ('inspect_existing', 'baseline_and_reproduce', 'preserve_contracts',
               'impact_and_incremental_change', 'new_subsystem_boundary',
               'integration_and_migration', 'regression_and_recovery'),
    'Unresolved': ('inspect_before_selection', 'preserve_existing_until_verified', 'conditional_paths'),
    'NotApplicable': (),
}


def plan(request):
    shape(request, ('schema', 'scope', 'requested', 'state', 'change', 'inspection', 'basis'))
    require(type(request['schema']) is int and request['schema'] == 1, 'unsupported schema')
    scope = ident(request['scope'])
    requested = request['requested']
    require(requested is None or requested in LIFECYCLES, 'invalid lifecycle')
    policy = requested or 'Hybrid'
    state = enum(request['state'], ('new', 'existing', 'unknown', 'not_applicable'))
    change = enum(request['change'], ('build', 'evolve', 'extend', 'unknown', 'not_applicable'))
    inspection = enum(request['inspection'], ('observed', 'supplied', 'unavailable'))
    string(request['basis'], 1200)
    require((state == 'not_applicable') == (change == 'not_applicable'), 'invalid applicability')
    require(state != 'not_applicable' or requested is None, 'explicit lifecycle cannot be skipped')
    require(state == 'unknown' or state == 'not_applicable' or inspection != 'unavailable', 'known state needs evidence')
    blockers, advisories = [], []
    if state == 'not_applicable':
        branch = 'NotApplicable'
    elif state == 'new' and change in ('evolve', 'extend'):
        branch = 'Unresolved'; blockers.append('new_scope_cannot_evolve_existing_system')
    elif state == 'existing' and change == 'build':
        branch = 'Unresolved'; blockers.append('existing_scope_build_requires_explicit_extension_or_isolated_scope')
    elif (policy == 'Greenfield' and state == 'existing') or (policy == 'Brownfield' and (state == 'new' or change == 'extend')):
        branch = 'Unresolved'; blockers.append('explicit_lifecycle_conflicts_with_scope')
    elif state == 'unknown' or change == 'unknown':
        branch = 'Unresolved'; advisories.append('inspect_and_resolve_before_changes')
    elif state == 'new':
        branch = 'Greenfield'
    elif change == 'extend':
        branch = 'Hybrid'
    else:
        branch = 'Brownfield'
    if branch in ('Brownfield', 'Hybrid') and inspection != 'observed':
        advisories.append('executor_must_verify_existing_baseline')
    obligations = list(OBLIGATIONS[branch])
    return dict(schema=1, scope=scope, requested=requested, policy=policy, branch=branch,
                request_sha256=digest(request), obligations=obligations, blockers=blockers,
                advisories=advisories, status='blocked' if blockers else 'conditional' if advisories else 'planned')


def audit(data):
    shape(data, ('schema', 'request', 'plan_sha256', 'prompt', 'mappings', 'review'))
    require(type(data['schema']) is int and data['schema'] == 1, 'unsupported schema')
    p = plan(data['request'])
    require(data['plan_sha256'] == digest(p), 'stale lifecycle plan')
    prompt = text(data['prompt'], 300000)
    ph = digest(prompt)
    mappings = {}
    for row in array(data['mappings'], 32):
        shape(row, ('id', 'fragment'))
        key = enum(row['id'], p['obligations'])
        require(key not in mappings, 'duplicate obligation')
        fragment = text(row['fragment'], 12000)
        require(fragment in prompt, 'obligation fragment missing from final text')
        mappings[key] = fragment
    blockers = list(p['blockers']) + ['missing:' + k for k in p['obligations'] if k not in mappings]
    r = data['review']
    if r is None:
        blockers.append('missing:host_lifecycle_review')
    else:
        shape(r, ('status', 'prompt_sha256', 'summary'))
        require(r['prompt_sha256'] == ph, 'stale lifecycle review')
        string(r['summary'], 1200)
        if enum(r['status'], ('pass', 'fail', 'unavailable')) != 'pass':
            blockers.append('host_lifecycle_review:' + r['status'])
    return dict(schema=1, scope=p['scope'], policy=p['policy'], branch=p['branch'], prompt_sha256=ph,
                status='blocked' if blockers else 'conditional_attestation' if p['advisories'] else 'review_ready_attestation',
                blockers=blockers, advisories=p['advisories'],
                limitations='Host-declared scope, inspection and semantic review; exact fragment coverage is not proof of code inspection, compatibility or task success.')


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('command', choices=('plan', 'audit'))
    parser.add_argument('ledger', help='JSON file or - for stdin')
    args = parser.parse_args(argv)
    try:
        result = (plan if args.command == 'plan' else audit)(read_json(args.ledger))
        print(json.dumps(result, indent=2, ensure_ascii=True, allow_nan=False))
        return 2 if result['status'] == 'blocked' else 0
    except (ValueError, TypeError, KeyError, OSError, RecursionError, OverflowError, AttributeError):
        print('Invalid lifecycle input; see lifecycle/ledger.md.', file=sys.stderr)
        return 1


if __name__ == '__main__':
    sys.exit(main())
