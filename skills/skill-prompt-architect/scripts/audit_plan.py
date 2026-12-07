"""Check a declared prompt coverage ledger, not LLM behavior or evidence truth."""
import argparse
import json
from pathlib import Path
import sys

MODES = {'Light', 'Full'}
PROFILES = {'Minimal', 'Balanced', 'Comprehensive'}
GREENFIELD = {'discovery', 'planning', 'architecture', 'modularity', 'language',
              'ecosystem', 'quality', 'test_strategy', 'review', 'verification', 'documentation'}


def audit_light_scope(plan):
    """Validate the declared Light implementation envelope; semantic review remains manual."""
    errors = []
    def require(condition, message):
        if not condition:
            errors.append(message)
    envelope = plan.get('light_plan')
    if not isinstance(envelope, dict):
        return ['Missing Light scope and implementation envelope']
    required = {r['id'] for r in plan['requirements']}
    confirmed = {r['id'] for r in plan['requirements'] if r.get('origin') == 'confirmed'}
    items = envelope.get('items', [])
    require(isinstance(items, list) and bool(items), 'Missing Light scope items')
    seen, covered = set(), set()
    for item in items:
        key = item['id']
        require(key not in seen, f'Duplicate Light scope item: {key}')
        seen.add(key)
        kind = item.get('kind')
        require(kind in ('feature', 'dependency', 'layer', 'artifact', 'workflow', 'control'), f'Invalid Light item kind: {key}')
        status = item.get('status')
        require(status in ('implement', 'defer'), f'Invalid Light scope status: {key}')
        origin = item.get('origin')
        require(origin in ('confirmed', 'necessary', 'optional'), f'Invalid Light scope origin: {key}')
        links = set(item.get('requirements', []))
        require(links <= required, f'Unknown Light requirement link: {key}')
        require(bool(item.get('reason')), f'Missing Light rationale: {key}')
        if status == 'implement':
            require(origin != 'optional', f'Optional expansion in Light: {key}')
            require(bool(links & confirmed), f'Light implementation not traced to confirmed requirement: {key}')
            require(bool(item.get('check')), f'Missing Light acceptance check: {key}')
            if origin == 'confirmed':
                covered.update(links & confirmed)
        else:
            require(origin == 'optional', f'Light defers required work: {key}')
    require(confirmed <= covered, 'Light omits confirmed requirements')
    choices = envelope.get('choices', [])
    roles = set()
    for choice in choices:
        role = choice['role']
        require(role not in roles, f'Conflicting Light approach for role: {role}')
        roles.add(role)
        require(bool(choice.get('winner') and choice.get('reason')), f'Missing Light winning approach: {role}')
        if choice.get('alternatives'):
            require(bool(choice.get('evidence') and choice.get('residual_check')), f'Missing Light conflict evidence/check: {role}')
    for key in ('design_envelope', 'downstream_scope_directive', 'downstream_simplicity_review'):
        require(bool(envelope.get(key)), f'Missing Light {key}')
    require(envelope.get('prompt_reviewed') is True, 'Light actual prompt review not declared')
    return errors


def audit(plan, strict_light=False):
    errors = []
    def require(condition, message):
        if not condition:
            errors.append(message)
    selection_mode = plan.get('selection_mode', 'Full')  # v3.0 ledgers remain valid
    require(isinstance(selection_mode, str) and selection_mode in MODES, 'Choose exactly one selection mode')
    profile = plan.get('profile')
    require(isinstance(profile, str) and profile in PROFILES, 'Choose exactly one profile')
    require(plan.get('depth') in ('lightweight', 'standard', 'deep'), 'State design depth')
    require(plan.get('discovery') in ('complete', 'partial', 'unavailable'), 'State discovery status')
    new = plan.get('task') in ('greenfield', 'substantial_redesign')
    if new and not plan.get('profile_override'):
        expected = 'Balanced' if selection_mode == 'Light' and plan.get('task') == 'greenfield' and not plan.get('high_risk') and not plan.get('complex_integration') else 'Comprehensive'
        require(profile == expected, f'New software defaults to {expected} in {selection_mode}')
    inventory = set(plan['verified_skills'])
    rows = {row['id']: row for row in plan['capabilities']}
    require(len(rows) == len(plan['capabilities']), 'Duplicate capability IDs')
    mandatory = set(GREENFIELD) if new else set()
    if plan.get('external_http'):
        mandatory.update(('security', 'integrations'))
    for key in sorted(mandatory):
        require(key in rows and rows[key].get('required') is True, f'Missing required capability: {key}')
    activations = {a['skill']: a for a in plan['activations']}
    require(len(activations) == len(plan['activations']), 'Duplicate activation')
    used = set()
    for name, a in activations.items():
        require(name in inventory, f'Unverified activation: {name}')
        require(bool(a.get('directive') and a.get('output')), f'Activation lacks directive/output: {name}')
        require(isinstance(a.get('step'), int) and isinstance(a.get('activity_step'), int) and a['step'] < a['activity_step'], f'Activation is not before activity: {name}')
    for key, row in rows.items():
        selected = set(row.get('selected', []))
        used.update(selected)
        require(selected <= inventory, f'Unverified selection: {key}')
        require(selected <= activations.keys(), f'Missing activation: {key}')
        if row.get('required'):
            require(bool(selected or row.get('fallback') or row.get('gap')), f'Uncovered capability: {key}')
        candidates = row.get('candidates', [])
        names = [c['skill'] for c in candidates]
        require(len(names) == len(set(names)), f'Duplicate candidate: {key}')
        require(selected <= set(names), f'Selected candidate missing disposition: {key}')
        for c in candidates:
            name, status = c['skill'], c.get('status')
            require(name in inventory, f'Unverified candidate: {name}')
            allowed = {'selected', 'provisional', 'equivalent', 'incompatible', 'not_applicable'}
            if selection_mode == 'Light':
                allowed.add('pragmatic')
            require(status in allowed, f'Invalid disposition for {selection_mode}: {name}')
            if status in ('selected', 'provisional'):
                require(name in selected, f'Candidate omitted: {name}')
                if status == 'provisional':
                    require(bool(c.get('inspection_required')), f'Provisional candidate lacks inspection: {name}')
                else:
                    require(bool(c.get('body_evidence')), f'Selected candidate lacks body evidence: {name}')
            else:
                require(name not in selected, f'Excluded candidate selected: {name}')
                if status == 'equivalent':
                    require(c.get('retained') in selected and c.get('retained') != name and bool(c.get('body_evidence')) and bool(c.get('retained_body_evidence')) and bool(c.get('obligation_mapping')) and c.get('full_equivalence') is True, f'Equivalence evidence incomplete: {name}')
                elif status == 'pragmatic':
                    retained = c.get('retained', [])
                    require(selection_mode == 'Light', f'Pragmatic exclusion only in Light: {name}')
                    require(bool(c.get('body_evidence') and c.get('reason') and c.get('residual_action') and c.get('residual_check')), f'Pragmatic evidence/residual coverage incomplete: {name}')
                    require(isinstance(retained, list) and set(retained) <= selected and name not in retained, f'Invalid pragmatic retained skills: {name}')
                    if retained:
                        require(bool(c.get('retained_body_evidence')), f'Pragmatic retained evidence missing: {name}')
                    else:
                        require(bool(row.get('fallback')), f'Pragmatic manual fallback missing: {name}')
                    require(c.get('full_equivalence') is not True, f'Pragmatic exclusion cannot assert equivalence: {name}')
                else:
                    require(bool(c.get('reason')), f'Exclusion lacks reason: {name}')
        if new and key in ('architecture', 'modularity'):
            require(bool(row.get('output')), f'Missing design output: {key}')
            for name in selected & activations.keys():
                require(activations[name].get('activity') == 'design' and isinstance(activations[name].get('activity_step'), int) and activations[name]['activity_step'] < plan.get('implementation_step', -1), f'Design activation too late: {name}')
    require(set(activations) <= used, 'Activation not mapped to capability')
    reqs = plan['requirements']
    require(bool(reqs), 'Missing requirement ledger')
    require(len({x['id'] for x in reqs}) == len(reqs), 'Duplicate requirement ID')
    for req in reqs:
        require(req.get('origin') in ('confirmed', 'derived', 'default') and bool(req.get('instruction')) and bool(req.get('check')), f'Untraceable requirement: {req["id"]}')
    if selection_mode == 'Light' and (strict_light or 'light_plan' in plan):
        errors.extend(audit_light_scope(plan))
    return errors


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('ledger', type=Path)
    parser.add_argument('--strict-light', action='store_true', help='Require the v3.2 Light implementation envelope; Full is unchanged')
    args = parser.parse_args()
    try:
        plan = json.loads(args.ledger.read_text(encoding='utf-8-sig'))
        errors = audit(plan, strict_light=args.strict_light)
    except (OSError, ValueError, TypeError, KeyError, AttributeError) as exc:
        print(f'FAIL: malformed or unreadable ledger: {exc}', file=sys.stderr)
        return 2
    if errors:
        for error in errors:
            print(f'FAIL: {error}')
        return 1
    print('PASS: declared ledger relationships; manually verify evidence and final prompt.')
    return 0


if __name__ == '__main__':
    sys.exit(main())
