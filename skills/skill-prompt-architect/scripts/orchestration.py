"""Select proportional host-assisted stages and audit their shared final handoff."""
import argparse
import json
import sys

import consistency
import lifecycle
import context_budget
import critic
import planning
import requirements
import research
import skill_gaps
import strategy
from research import array, digest, enum, ident, read_json, require, shape, string

SIGNALS = ('material_ambiguity', 'external_facts', 'environment_facts', 'material_alternatives',
           'binding_feasibility', 'high_impact', 'complex_dependencies', 'cross_system',
           'context_limit', 'specialist_gap')
MODULES = ('requirements', 'research', 'strategy', 'planning', 'critic', 'consistency',
           'context_budget', 'skill_gaps')
READY = ('review_ready_attestation', 'conditional_attestation')


def unique_enum(values, options):
    result = [enum(v, options) for v in array(values, len(options))]
    require(len(set(result)) == len(result), 'duplicate entry')
    return set(result)


def plan(request):
    """No inference or tool calls: host declares grounded signals and existing mode resolution."""
    shape(request, ('schema', 'scope', 'requested_mode', 'resolved_mode', 'policy',
                    'signals', 'requested_modules', 'research_access'), ('lifecycle',))
    require(type(request['schema']) is int and request['schema'] in (1, 2), 'unsupported schema')
    modern = request['schema'] == 2
    require(('lifecycle' in request) == modern, 'schema 2 requires lifecycle; schema 1 is historical')
    scope = ident(request['scope'])
    requested = request['requested_mode']
    require(requested is None or requested in ('Light', 'Full', 'Auto'), 'invalid requested mode')
    mode = enum(request['resolved_mode'], ('Light', 'Full'))
    require(requested not in ('Light', 'Full') or mode == requested, 'explicit mode changed')
    policy = enum(request['policy'], ('direct', 'adaptive'))
    access = enum(request['research_access'], ('none', 'local', 'public'))
    signals = unique_enum(request['signals'], SIGNALS)
    explicit = unique_enum(request['requested_modules'], MODULES)
    chosen = {m: ['explicit_request'] for m in explicit}
    blockers, advisories = [], []
    life = lifecycle.plan(request['lifecycle']) if modern else None
    if modern:
        require(life['scope'] == scope, 'lifecycle scope mismatch')
        blockers.extend('lifecycle:' + x for x in life['blockers'])
        advisories.extend('lifecycle:' + x for x in life['advisories'])

    def add(module, reason):
        reasons = chosen.setdefault(module, [])
        if reason not in reasons:
            reasons.append(reason)

    if policy == 'adaptive':
        rules = {
            'requirements': {'material_ambiguity', 'binding_feasibility', 'complex_dependencies', 'cross_system'},
            'research': {'external_facts', 'environment_facts'},
            'strategy': {'material_alternatives', 'binding_feasibility'},
            'planning': {'complex_dependencies', 'cross_system'},
            'critic': {'high_impact', 'cross_system'},
            'consistency': {'high_impact', 'cross_system', 'material_ambiguity'},
            'context_budget': {'context_limit'},
        }
        for module, triggers in rules.items():
            for signal in sorted(signals & triggers):
                add(module, signal)
        if 'specialist_gap' in signals:
            if access == 'public':
                add('skill_gaps', 'specialist_gap')
            else:
                advisories.append('external_gap_search_not_authorized')
    if 'strategy' in chosen:
        add('research', 'strategy_dependency')
    if set(chosen) & {'research', 'strategy', 'planning', 'critic', 'consistency', 'context_budget'}:
        add('requirements', 'shared_requirements_baseline')
    if 'research' in chosen:
        if access == 'none':
            blockers.append('research_access_unavailable')
        elif 'external_facts' in signals and access != 'public':
            blockers.append('external_facts_require_authorized_source_access')
    if 'skill_gaps' in chosen and access != 'public':
        blockers.append('external_gap_search_not_authorized')

    stages = []
    def stage(name, phase, reasons):
        stages.append({'id': name, 'phase': phase, 'reasons': reasons})
    if modern and life['branch'] != 'NotApplicable':
        stage('lifecycle', 'before_design', ['project_lifecycle_' + life['branch'].lower()])
    for name in ('requirements', 'research', 'strategy', 'skill_gaps'):
        if name in chosen:
            stage(name, 'before_design', chosen[name])
    stage('engine', 'design', ['original_' + mode.lower() + '_workflow'])
    for name in ('planning', 'context_budget', 'critic', 'consistency'):
        if name in chosen:
            stage(name, 'refine_and_review', chosen[name])
    stage('final_handoff', 'delivery', ['final_text_and_original_mode_audit'])
    result = {'schema': request['schema'], 'scope': scope, 'mode': mode, 'policy': policy,
            'request_sha256': digest(request), 'stages': stages,
            'status': 'blocked' if blockers else 'planned', 'blockers': blockers,
            'advisories': advisories, 'not_automatic': ['benchmark', 'optimization', 'installation', 'memory_writes', 'task_execution']}
    if modern:
        result['lifecycle'] = life
        result['requested_mode'] = requested or 'Auto'
    return result


def audit(data, today=None):
    """Re-run existing validators on actual submitted ledgers, not claimed PASS summaries."""
    shape(data, ('schema', 'request', 'plan_sha256', 'ledgers', 'prompt', 'mode_audit'))
    require(type(data['schema']) is int and data['schema'] in (1, 2), 'unsupported schema')
    p = plan(data['request'])
    require(data['schema'] == p['schema'], 'delivery/request schema mismatch')
    require(data['plan_sha256'] == digest(p), 'orchestration plan changed')
    mode, scope = p['mode'], p['scope']
    active = {s['id'] for s in p['stages']} & set(MODULES)
    ledgers = data['ledgers']
    allowed = active | ({'handoff'} if 'requirements' in active else set())
    if p['schema'] == 2 and p['lifecycle']['branch'] != 'NotApplicable':
        allowed.add('lifecycle')
    require(isinstance(ledgers, dict) and set(ledgers) <= allowed, 'unplanned ledger')
    prompt = requirements.text(data['prompt'], 300000)
    ph = digest(prompt)
    blockers, advisories, reports = list(p['blockers']), list(p['advisories']), {}
    for name in sorted(allowed - set(ledgers)):
        blockers.append('missing:' + name)
    def record(name, result, accepted):
        status = result['status']
        reports[name] = status
        if status not in accepted:
            blockers.append(name + ':' + status)
        elif status == 'conditional_attestation':
            advisories.append(name + ':conditional_attestation')
    if 'lifecycle' in ledgers:
        l = ledgers['lifecycle']
        require(l['request'] == data['request']['lifecycle'] and l['prompt'] == prompt, 'lifecycle final handoff mismatch')
        record('lifecycle', lifecycle.audit(l), READY)
    active_requirements = set()
    if 'requirements' in ledgers:
        b = ledgers['requirements']
        r = requirements.baseline(b)
        require(r['scope'] == scope, 'requirements scope mismatch')
        active_requirements = set(r['active_ids'])
        record('requirements', r, READY)
    if 'research' in ledgers:
        r = research.audit(ledgers['research'], today=today)
        require(ledgers['research']['plan']['scope'] == scope, 'research scope mismatch')
        record('research', r, ('review_ready_attestation',))
        if 'requirements' in ledgers:
            for decision in ledgers['research']['decisions']:
                if not set(decision['requirement_ids']) <= active_requirements:
                    blockers.append('research:decision_outside_active_scope:' + decision['id'])
    if 'strategy' in ledgers:
        s = ledgers['strategy']
        require('requirements' in ledgers and 'research' in ledgers, 'strategy upstream missing')
        require(s['baseline_sha256'] == digest(ledgers['requirements']) and s['research_sha256'] == digest(ledgers['research']), 'strategy upstream mismatch')
        record('strategy', strategy.strategy(s, today=today), READY)
        # If two registries address the same named alternatives and requirements,
        # they cannot silently select different options. Other semantic overlaps
        # are for the host to reconcile.
        ids = {a['id'] for a in s['alternatives']}
        criterion_ids = {rid for c in s['criteria'] for rid in c['requirement_ids']}
        for decision in ledgers['research']['decisions']:
            if (ids == {a['id'] for a in decision['alternatives']}
                    and criterion_ids.intersection(decision['requirement_ids'])
                    and decision['selected'] is not None
                    and decision['selected'] != s['selection']['alternative_id']):
                blockers.append('strategy:research_selection_conflict:' + decision['id'])
    if 'skill_gaps' in ledgers:
        g = ledgers['skill_gaps']
        require(g['mode'] == mode, 'gap mode mismatch')
        skill_gaps.assess(g)
        reports['skill_gaps'] = 'advisory_assessed'
    if 'handoff' in ledgers:
        h = ledgers['handoff']
        require('requirements' in ledgers and h['baseline_sha256'] == digest(ledgers['requirements']), 'handoff upstream mismatch')
        require(h['mode'] == mode and h['prompt_sha256'] == ph and h['prompt'] == prompt, 'handoff final prompt mismatch')
        record('handoff', requirements.handoff(h), READY)
    if 'context_budget' in ledgers:
        c = ledgers['context_budget']
        shape(c, ('ledger', 'prompt_sha256', 'final_tokens', 'count_method'))
        require(c['prompt_sha256'] == ph and c['ledger']['mode'] == mode, 'context final prompt mismatch')
        result = context_budget.plan(c['ledger'])
        record('context_budget', result, ('planned',))
        count = research.integer(c['final_tokens'], 1, 10**9)
        method = enum(c['count_method'], ('target_tokenizer', 'estimate'))
        if method != 'target_tokenizer' or result['count_method'] != 'target_tokenizer':
            blockers.append('context:unverified_token_count')
        if count > result['available']:
            blockers.append('context:final_prompt_over_budget')
    if 'critic' in ledgers:
        c = ledgers['critic']
        require('requirements' in ledgers and c['baseline_sha256'] == digest(ledgers['requirements']), 'critic baseline mismatch')
        for name in ('research', 'strategy'):
            require(c[name + '_sha256'] == (digest(ledgers[name]) if name in ledgers else None), 'critic upstream mismatch')
        require(c['mode'] == mode and c['delivery_sha256'] == ph, 'critic final prompt mismatch')
        record('critic', critic.audit(c, today=today), READY)
    if 'planning' in ledgers:
        g = ledgers['planning']
        require('requirements' in ledgers and g['baseline_sha256'] == digest(ledgers['requirements']), 'planning baseline mismatch')
        require('handoff' in ledgers and g['handoff'] == ledgers['handoff'] and g['mode'] == mode, 'planning final handoff mismatch')
        require(g['critic_sha256'] == (digest(ledgers['critic']) if 'critic' in ledgers else None), 'planning critic mismatch')
        record('planning', planning.plan(g), ('plan_ready_attestation', 'conditional_attestation'))
    if 'consistency' in ledgers:
        c = ledgers['consistency']
        shape(c, ('ledger', 'prompt_sha256'))
        require(c['prompt_sha256'] == ph, 'consistency final prompt mismatch')
        record('consistency', consistency.audit(c['ledger'], today=today), ('declared_checks_pass',))
    attestation = data['mode_audit']
    if attestation is None:
        blockers.append('missing:original_mode_audit')
    else:
        shape(attestation, ('mode', 'prompt_sha256', 'status', 'summary'))
        require(attestation['mode'] == mode and attestation['prompt_sha256'] == ph, 'original mode audit mismatch')
        status = enum(attestation['status'], ('pass', 'fail', 'unavailable'))
        string(attestation['summary'], 1200)
        if status != 'pass':
            blockers.append('original_mode_audit:' + status)
        reports['original_mode_audit'] = status + '_host_attestation'
    return {'schema': p['schema'], 'mode': mode, 'plan_sha256': data['plan_sha256'], 'prompt_sha256': ph,
            'status': 'blocked' if blockers else ('conditional_attestation' if advisories else 'review_ready_attestation'),
            'blockers': blockers, 'advisories': advisories, 'reports': reports,
            'limitations': 'Host-declared signals, consent, counts and original audit. Revalidates supplied ledgers; does not interpret prose, invoke models, search, execute tasks, or prove truth.'}


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('command', choices=('plan', 'audit'))
    parser.add_argument('ledger', help='JSON file or - for stdin')
    args = parser.parse_args(argv)
    try:
        data = read_json(args.ledger)
        result = plan(data) if args.command == 'plan' else audit(data)
        print(json.dumps(result, indent=2, ensure_ascii=True, allow_nan=False))
        return 2 if result['status'] == 'blocked' else 0
    except (ValueError, TypeError, KeyError, OSError, RecursionError, OverflowError, AttributeError):
        print('Invalid orchestration input or inconsistent evidence; see orchestration/ledger.md.', file=sys.stderr)
        return 1


if __name__ == '__main__':
    sys.exit(main())
