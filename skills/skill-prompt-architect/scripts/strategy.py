"""Evaluate declared alternatives and residual risks against frozen requirements and evidence."""
import argparse
import json
import math
import sys

import research
import requirements
from research import (array, digest, enum, ident, index, read_json, refs,
                      require, shape, string)

DIMENSIONS = ('technical', 'economic', 'resources', 'integration', 'operational',
              'security', 'legal')
SEVERITIES = ('low', 'moderate', 'high', 'critical')
HARD = ('required', 'maximum', 'minimum')
PREFERENCE = ('minimize', 'maximize')


def number(value):
    require(type(value) in (int, float) and abs(value) <= 10**15
            and math.isfinite(value), 'invalid finite measurement')
    return value


def evaluate(data, today=None):
    """Recompute both upstream audits; never accept a caller-supplied pass report."""
    shape(data, ('schema', 'baseline', 'baseline_sha256', 'research', 'research_sha256',
                 'criteria', 'criteria_sha256', 'alternatives', 'selection'), ('research_decision_id',))
    require(type(data['schema']) is int and data['schema'] == 1, 'unsupported schema')
    baseline = requirements.baseline(data['baseline'])
    evidence = research.audit(data['research'], today=today)
    require(data['baseline_sha256'] == baseline['baseline_sha256'], 'baseline changed')
    require(data['research_sha256'] == evidence['ledger_sha256'], 'research changed')
    require(baseline['scope'] == data['research']['plan']['scope'], 'scope mismatch')
    reqs = index(data['baseline']['requirements'])
    sources = index(data['baseline']['brief']['inputs'], 128)
    claims = {c['id']: c for c in evidence['claims']}
    scope_ids = set(baseline['active_ids'] + baseline['excluded_ids'] + baseline['deferred_ids'])
    require(data['criteria_sha256'] == digest(data['criteria']), 'criteria changed')
    criteria = index(data['criteria'], 64)
    require(criteria, 'no comparison criteria')
    covered = set()
    for cid, c in criteria.items():
        shape(c, ('id', 'label', 'kind', 'requirement_ids', 'unit', 'limit', 'rationale'))
        string(c['label'], 200)
        kind = enum(c['kind'], HARD + PREFERENCE)
        ids = refs(c['requirement_ids'], reqs, 1)
        string(c['rationale'], 1200)
        if kind in HARD:
            covered.update(ids)
            if set(ids) & set(baseline['excluded_ids'] + baseline['deferred_ids']):
                require(kind == 'required', 'scope guard must be boolean')
        else:
            require(set(ids) <= set(baseline['active_ids']), 'preference outside active scope')
        if kind == 'required':
            require(c['unit'] is None and c['limit'] is None, 'boolean criterion has no unit/limit')
        else:
            string(c['unit'], 80)
            if kind in ('maximum', 'minimum'):
                number(c['limit'])
            else:
                require(c['limit'] is None, 'preference has no hard limit')
    require(scope_ids <= covered, 'missing mandatory scope or exclusion criterion')

    def backed(ids):
        links = refs(ids, claims)
        return bool(links) and all(claims[c]['status'] == 'supported_attestation' for c in links)

    alternatives = index(data['alternatives'], 16)
    require(len(alternatives) >= 2, 'compare at least two distinct alternatives')
    require(len({a.get('label') for a in alternatives.values()}) == len(alternatives), 'duplicate alternative label')
    results = {}
    for aid, a in alternatives.items():
        shape(a, ('id', 'label', 'description', 'assessments', 'dimensions', 'risks'))
        string(a['label'], 200)
        string(a['description'], 1200)
        assessments = index(a['assessments'], 64)
        require(set(assessments) == set(criteria), 'incomplete or extra criterion assessments')
        states, values, failures, unknowns, warnings = {}, {}, [], [], []
        for cid, entry in assessments.items():
            shape(entry, ('id', 'value', 'claim_ids', 'rationale'))
            string(entry['rationale'], 1200)
            kind = criteria[cid]['kind']
            value = entry['value']
            if value is not None:
                if kind == 'required':
                    require(type(value) is bool, 'expected boolean assessment')
                else:
                    number(value)
            supported = backed(entry['claim_ids'])
            if value is None or not supported:
                state = 'unknown'
            elif kind == 'required':
                state = 'pass' if value else 'fail'
            elif kind == 'maximum':
                state = 'pass' if value <= criteria[cid]['limit'] else 'fail'
            elif kind == 'minimum':
                state = 'pass' if value >= criteria[cid]['limit'] else 'fail'
            else:
                state = 'comparable'
                values[cid] = value
            states[cid] = state
            if kind in HARD and state != 'pass':
                (failures if state == 'fail' else unknowns).append('criterion:' + cid)
        risks = index(a['risks'], 128)
        dimensions = index(a['dimensions'], 7)
        require(set(dimensions) == set(DIMENSIONS), 'all seven feasibility dimensions required')
        risk_results = {}
        for rid, risk in risks.items():
            shape(risk, ('id', 'dimension', 'description', 'inherent', 'residual', 'state',
                         'treatment', 'claim_ids', 'validation', 'authorization'))
            dim = enum(risk['dimension'], DIMENSIONS)
            string(risk['description'], 1200)
            inherent = enum(risk['inherent'], SEVERITIES)
            residual = enum(risk['residual'], SEVERITIES)
            state = enum(risk['state'], ('open', 'controlled', 'accepted'))
            string(risk['treatment'], 1200)
            string(risk['validation'], 1200)
            supported = backed(risk['claim_ids'])
            auth = requirements.anchor_list(risk['authorization'], sources, 1 if state == 'accepted' else 0,
                                            {'request', 'confirmation'})
            require(state == 'accepted' or not auth, 'authorization only for accepted risk')
            require(state != 'open' or SEVERITIES.index(residual) >= SEVERITIES.index(inherent),
                    'open risk cannot claim reduced severity')
            if not supported:
                unknowns.append('risk_evidence:' + rid)
            elif residual == 'critical' or (residual == 'high' and state != 'accepted'):
                # A declared control may still leave high residual risk; do not clear it silently.
                unknowns.append('residual_risk:' + rid)
            elif state == 'open' or residual in ('moderate', 'high') or state == 'accepted':
                warnings.append('residual_risk:' + rid)
            risk_results[rid] = {'dimension': dim, 'residual': residual, 'state': state,
                                 'supported_attestation': supported}
        for did, dim in dimensions.items():
            shape(dim, ('id', 'status', 'rationale', 'claim_ids'))
            state = enum(dim['status'], ('feasible', 'infeasible', 'unknown', 'not_applicable'))
            string(dim['rationale'], 1200)
            supported = backed(dim['claim_ids'])
            has_risks = any(r['dimension'] == did for r in risks.values())
            if state == 'not_applicable':
                require(not has_risks and not dim['claim_ids'], 'not-applicable dimension cannot claim risks or evidence')
                # Applicability is a host assessment, not verified by the CLI.
            elif state == 'unknown' or not supported:
                unknowns.append('dimension:' + did)
            elif state == 'infeasible':
                failures.append('dimension:' + did)
        status = ('infeasible_attestation' if failures else 'unresolved' if unknowns else
                  'conditional_attestation' if warnings else 'feasible_attestation')
        results[aid] = {'id': aid, 'status': status, 'criteria': states, 'preference_values': values,
                        'failures': failures, 'blockers': unknowns, 'warnings': warnings,
                        'risks': risk_results,
                        'warning_severity': max((SEVERITIES.index(r['residual']) + 1 for rid, r in risk_results.items()
                                                 if 'residual_risk:' + rid in warnings), default=0)}
    return baseline, evidence, criteria, results, sources


def feasibility(data, today=None):
    baseline, evidence, _, results, _ = evaluate(data, today)
    blocked = baseline['status'] == 'blocked' or evidence['status'] == 'blocked'
    return {'status': 'blocked' if blocked else 'assessed_attestation',
            'baseline_sha256': baseline['baseline_sha256'], 'research_sha256': evidence['ledger_sha256'],
            'criteria_sha256': data['criteria_sha256'], 'as_of': evidence['as_of'], 'alternatives': list(results.values()),
            'upstream': {'requirements': baseline['status'], 'research': evidence['status']},
            'note': 'Declared assessments only; no independent feasibility, legal, risk or consent verification.'}


def strategy(data, today=None):
    baseline, evidence, criteria, results, sources = evaluate(data, today)
    prefs = [cid for cid, c in criteria.items() if c['kind'] in PREFERENCE]
    viable = [aid for aid, r in results.items() if r['status'] in ('feasible_attestation', 'conditional_attestation')]
    unknown = [aid for aid, r in results.items() if r['status'] == 'unresolved']
    complete = all(set(results[aid]['preference_values']) == set(prefs) for aid in viable)

    def dominates(a, b):
        av, bv = results[a]['preference_values'], results[b]['preference_values']
        deltas = [(av[c] - bv[c]) * (1 if criteria[c]['kind'] == 'maximize' else -1) for c in prefs]
        # Do not let faster/cheaper alternatives dominate options with lower
        # maximum residual warning severity. This is not a full risk model.
        ar, br = results[a]['warning_severity'], results[b]['warning_severity']
        return ar <= br and all(d >= 0 for d in deltas) and (any(d > 0 for d in deltas) or ar < br)

    frontier = [a for a in viable if not any(dominates(b, a) for b in viable if b != a)] if complete else []
    choice = shape(data['selection'], ('alternative_id', 'rationale', 'authorization'))
    selected = choice['alternative_id']
    string(choice['rationale'], 1200)
    auth = requirements.anchor_list(choice['authorization'], sources, kinds={'request', 'confirmation'})
    if selected is not None:
        require(ident(selected) in results, 'unknown selected alternative')
    else:
        require(not auth, 'unselected decision cannot claim authorization')
    blockers = []
    if 'research_decision_id' in data:
        did = ident(data['research_decision_id'])
        registered = index(data['research']['decisions'])
        require(did in registered, 'unknown research decision')
        require(set(index(registered[did]['alternatives'])) == set(results), 'research decision alternative mismatch')
        require(set(registered[did]['requirement_ids']) <= set(baseline['active_ids']), 'research decision outside active scope')
        if registered[did]['selected'] is not None and selected is not None and registered[did]['selected'] != selected:
            blockers.append('research_decision_conflict')
    if baseline['status'] == 'blocked' or evidence['status'] == 'blocked':
        blockers.append('upstream_blocked')
    if unknown:
        blockers.append('unresolved_alternatives')
    if not complete:
        blockers.append('incomplete_preferences')
    if not viable:
        blockers.append('no_eligible_alternative')
    if selected is not None and selected not in frontier:
        blockers.append('selection_not_on_frontier')
    if selected is not None and len(frontier) > 1 and not auth:
        blockers.append('tradeoff_authorization_missing')
    conditional = (baseline['status'] != 'review_ready_attestation' or evidence['status'] != 'review_ready_attestation'
                   or (selected is not None and bool(results[selected]['warnings'])))
    if blockers:
        status = 'blocked'
    elif selected is None:
        status = 'tradeoff_required' if len(frontier) > 1 else 'candidate_available'
    else:
        status = 'conditional_attestation' if conditional else 'review_ready_attestation'
    return {'status': status, 'ledger_sha256': digest(data), 'baseline_sha256': baseline['baseline_sha256'],
            'research_sha256': evidence['ledger_sha256'], 'criteria_sha256': data['criteria_sha256'], 'as_of': evidence['as_of'],
            'frontier': frontier, 'selected': selected, 'unresolved': unknown,
            'blockers': blockers, 'alternatives': list(results.values()),
            'note': 'Pareto comparison of declared, evidence-linked measurements only. Host must review comparable units, relevance, consent, residual risks and semantic truth.'}


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('command', choices=('feasibility', 'compare'))
    parser.add_argument('ledger', help='JSON file or - for stdin')
    args = parser.parse_args(argv)
    try:
        result = (feasibility if args.command == 'feasibility' else strategy)(read_json(args.ledger))
        print(json.dumps(result, indent=2, ensure_ascii=True, allow_nan=False))
        return 2 if result['status'] == 'blocked' else 0
    except (ValueError, TypeError, KeyError, OSError, RecursionError, OverflowError):
        print('Invalid strategy input or inaccessible file; see strategy/ledger.md.', file=sys.stderr)
        return 1


if __name__ == '__main__':
    sys.exit(main())
