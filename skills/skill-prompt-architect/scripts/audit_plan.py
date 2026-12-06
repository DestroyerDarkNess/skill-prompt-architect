"""Check a declared prompt coverage ledger, not LLM behavior or evidence truth."""
import argparse
import json
from pathlib import Path
import sys

PROFILES = {'Minimal', 'Balanced', 'Comprehensive'}
GREENFIELD = {'discovery', 'planning', 'architecture', 'modularity', 'language',
              'ecosystem', 'quality', 'test_strategy', 'review', 'verification', 'documentation'}


def audit(plan):
    errors = []
    def require(condition, message):
        if not condition:
            errors.append(message)
    profile = plan.get('profile')
    require(isinstance(profile, str) and profile in PROFILES, 'Choose exactly one profile')
    require(plan.get('depth') in ('lightweight', 'standard', 'deep'), 'State design depth')
    require(plan.get('discovery') in ('complete', 'partial', 'unavailable'), 'State discovery status')
    new = plan.get('task') in ('greenfield', 'substantial_redesign')
    if new and not plan.get('profile_override'):
        require(profile == 'Comprehensive', 'New software defaults to Comprehensive')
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
            require(status in ('selected', 'provisional', 'equivalent', 'incompatible', 'not_applicable'), f'Missing disposition: {name}')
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
    return errors


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('ledger', type=Path)
    args = parser.parse_args()
    try:
        plan = json.loads(args.ledger.read_text(encoding='utf-8-sig'))
        errors = audit(plan)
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
