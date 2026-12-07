"""Audit bounded adversarial review rounds against a frozen requirements baseline."""
import argparse
import json
import sys

import requirements
import research
import strategy
from research import (array, boolean, digest, enum, index, integer, read_json,
                      refs, require, shape, string)

LENSES = ('problem', 'scope', 'alternatives', 'feasibility', 'architecture',
          'failure_modes', 'security', 'verification')
SEVERITIES = ('low', 'moderate', 'high', 'critical')
ESSENTIAL = {'problem', 'scope', 'verification'}


def span(value, prompt):
    """Anchor an observation to exact Unicode codepoint offsets, not a fuzzy match."""
    shape(value, ('start', 'end', 'quote'))
    start = integer(value['start'], 0, len(prompt))
    end = integer(value['end'], start + 1, len(prompt))
    require(requirements.text(value['quote'], 16000) == prompt[start:end], 'proposal span mismatch')
    return value['quote']


def audit(data, today=None):
    shape(data, ('schema', 'mode', 'baseline', 'baseline_sha256', 'research',
                 'research_sha256', 'strategy', 'strategy_sha256', 'max_rounds',
                 'rounds', 'delivery_sha256'))
    require(type(data['schema']) is int and data['schema'] == 1, 'unsupported schema')
    mode = enum(data['mode'], ('Light', 'Full'))
    baseline = requirements.baseline(data['baseline'])
    require(data['baseline_sha256'] == baseline['baseline_sha256'], 'baseline changed')
    reqs = index(data['baseline']['requirements'])
    sources = index(data['baseline']['brief']['inputs'], 128)
    claims = {}
    upstream = {'requirements': baseline['status']}
    for name in ('research', 'strategy'):
        payload = data[name]
        if payload is None:
            require(data[name + '_sha256'] is None, 'absent upstream has fingerprint')
            continue
        require(data[name + '_sha256'] == digest(payload), 'upstream changed')
        if name == 'research':
            report = research.audit(payload, today=today)
            require(payload['plan']['scope'] == baseline['scope'], 'research scope mismatch')
            claims = {row['id']: row for row in report['claims']}
        else:
            require(data['research'] is not None, 'strategy requires research')
            require(payload.get('baseline_sha256') == data['baseline_sha256'] and
                    payload.get('research_sha256') == data['research_sha256'], 'strategy upstream mismatch')
            report = strategy.strategy(payload, today=today)
        upstream[name] = report['status']

    def evidence(ids):
        ids = refs(ids, claims)
        return bool(ids) and all(claims[c]['status'] == 'supported_attestation' for c in ids)

    limit = integer(data['max_rounds'], 1, 4)
    rounds = array(data['rounds'], limit)
    require(rounds, 'missing review round')
    all_findings, outstanding, closed, summaries = {}, {}, {}, []
    previous = None
    previous_prompt = None
    for pos, row in enumerate(rounds, 1):
        shape(row, ('round', 'previous_sha256', 'proposal', 'review_method',
                    'lenses', 'findings', 'responses'))
        require(integer(row['round'], 1, limit) == pos, 'nonsequential review round')
        require(row['previous_sha256'] == previous, 'review chain mismatch')
        enum(row['review_method'], ('same_agent_separate_pass', 'separate_session'))
        proposal = shape(row['proposal'], ('prompt', 'prompt_sha256', 'mappings',
                         'exclusion_guards', 'disclosed_ambiguities'))
        prompt = requirements.text(proposal['prompt'], 300000)
        current = digest(prompt)
        require(proposal['prompt_sha256'] == current, 'proposal changed')
        handoff = requirements.handoff(dict(proposal, schema=1, mode=mode,
                    baseline=data['baseline'], baseline_sha256=data['baseline_sha256']))
        lenses = index(row['lenses'], len(LENSES))
        require(set(lenses) == set(LENSES), 'missing review lens')
        responses = index(row['responses'], 256)
        require(set(responses) == set(all_findings), 'every prior finding needs a fresh response')
        for fid, response in responses.items():
            finding = all_findings[fid]
            shape(response, ('id', 'disposition', 'rationale', 'anchor', 'claim_ids', 'authorization'))
            disposition = enum(response['disposition'], ('open', 'fixed', 'refuted', 'accepted', 'escalate'))
            string(response['rationale'], 1200)
            quote = span(response['anchor'], prompt) if response['anchor'] is not None else None
            supported = evidence(response['claim_ids'])
            auth = requirements.anchor_list(response['authorization'], sources,
                1 if disposition == 'accepted' else 0, {'request', 'confirmation'})
            require(disposition == 'accepted' or not auth, 'unexpected authorization')
            if disposition in ('open', 'escalate'):
                # Do not discard the original evidence or severity on subsequent rounds.
                outstanding[fid] = finding
                closed.pop(fid, None)
                continue
            if disposition == 'fixed':
                require(finding['upstream'] == 'none', 'upstream changes require a new audited ledger')
                require(current != finding['origin_sha256'] and quote and quote != finding['quote'], 'fix requires changed proposal and corrective span')
                require(finding['basis'] == 'textual' or supported, 'external fix requires supported evidence')
            elif disposition == 'refuted':
                require(supported or (finding['basis'] == 'textual' and quote and quote != finding['quote']),
                        'refutation requires contrary evidence or distinct textual span')
            else:
                require(finding['severity'] in ('low', 'moderate') and finding['lens'] not in ESSENTIAL
                        and finding['lens'] != 'security' and finding['upstream'] == 'none' and not finding['binding'], 'finding cannot be waived')
                require(finding['basis'] == 'textual' or supported, 'uncertain external finding cannot be waived')
            closed[fid] = {'id': fid, 'disposition': disposition, 'round': pos,
                           'proposal_sha256': current}
            outstanding.pop(fid, None)

        for fid, finding in index(row['findings'], 64).items():
            require(fid not in all_findings, 'finding ID reused')
            shape(finding, ('id', 'lens', 'severity', 'basis', 'kind', 'description',
                            'impact', 'counterproposal', 'validation', 'anchor',
                            'requirement_ids', 'claim_ids', 'upstream', 'binding'))
            enum(finding['lens'], LENSES)
            enum(finding['severity'], SEVERITIES)
            basis = enum(finding['basis'], ('textual', 'external', 'hypothesis'))
            kind = enum(finding['kind'], ('defect', 'omission', 'alternative', 'uncertainty'))
            for key in ('description', 'impact', 'counterproposal', 'validation'):
                string(finding[key], 1200)
            binding = boolean(finding['binding'])
            ids = refs(finding['requirement_ids'], reqs)
            require(not binding or ids, 'binding finding requires requirement references')
            target = enum(finding['upstream'], ('none', 'requirements', 'research', 'strategy'))
            require(target == 'none' or target in upstream, 'unavailable upstream target')
            quote = span(finding['anchor'], prompt) if finding['anchor'] is not None else None
            require(quote is not None or (kind == 'omission' and ids), 'finding needs span or omitted requirement')
            supported = evidence(finding['claim_ids'])
            # Missing backing is uncertainty, never proof that the objection is true or false.
            state = 'textual_attestation' if basis == 'textual' else (
                'supported_attestation' if basis == 'external' and supported else 'unresolved_hypothesis')
            entry = {'id': fid, 'lens': finding['lens'], 'severity': finding['severity'],
                     'basis': basis, 'evidence_status': state, 'quote': quote,
                     'upstream': target, 'binding': binding, 'first_round': pos, 'origin_sha256': current}
            all_findings[fid] = entry
            outstanding[fid] = entry

        open_lenses = {f['lens'] for f in outstanding.values()}
        unknown_lenses = []
        for lens, assessment in lenses.items():
            shape(assessment, ('id', 'status', 'rationale'))
            status = enum(assessment['status'], ('clear', 'findings', 'unknown', 'not_applicable'))
            string(assessment['rationale'], 1200)
            require(status != 'not_applicable' or lens not in ESSENTIAL, 'essential lens cannot be skipped')
            require((lens in open_lenses) == (status == 'findings'), 'lens status disagrees with open findings')
            if status == 'unknown':
                unknown_lenses.append(lens)
        summaries.append({'round': pos, 'proposal_sha256': current,
                          'handoff': handoff['status'], 'review_method': row['review_method'],
                          'unknown_lenses': unknown_lenses, 'open_ids': sorted(outstanding)})
        previous = digest(row)
        previous_prompt = current

    require(data['delivery_sha256'] == previous_prompt, 'delivery differs from last reviewed proposal')
    last = summaries[-1]
    blockers = ['upstream:' + k for k, v in upstream.items()
                if v not in ('review_ready_attestation', 'conditional_attestation')]
    if last['handoff'] == 'blocked':
        blockers.append('requirements_handoff')
    blockers += ['unknown_lens:' + lens for lens in last['unknown_lenses']]
    # Low observations may remain advisories, but never waive binding or upstream issues.
    blockers += ['finding:' + fid for fid, f in outstanding.items()
                 if f['binding'] or f['severity'] != 'low' or f['lens'] in ESSENTIAL or f['lens'] == 'security' or f['upstream'] != 'none']
    if blockers:
        status = 'budget_exhausted' if len(rounds) == limit else 'revision_required'
    elif outstanding or any(c['disposition'] == 'accepted' for c in closed.values()) or last['handoff'] != 'review_ready_attestation' or any(v == 'conditional_attestation' for v in upstream.values()):
        status = 'conditional_attestation'
    else:
        status = 'review_ready_attestation'
    # Report IDs and statuses only; do not echo proposal, source excerpts or finding text.
    return {'status': status, 'mode': mode, 'ledger_sha256': digest(data),
            'baseline_sha256': baseline['baseline_sha256'], 'delivery_sha256': previous_prompt,
            'upstream': upstream, 'rounds': summaries, 'remaining_rounds': limit-len(rounds),
            'blockers': blockers, 'open_findings': [{k: v for k, v in f.items() if k != 'quote'} for f in outstanding.values()],
            'closed_findings': list(closed.values()),
            'note': 'Declared review and exact spans only; host must verify semantic correctness, evidence relevance, actual consent and reviewer independence. No task execution or prompt modification.'}


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('command', choices=('audit',))
    parser.add_argument('ledger', help='JSON file or - for stdin')
    args = parser.parse_args(argv)
    try:
        result = audit(read_json(args.ledger))
        print(json.dumps(result, indent=2, ensure_ascii=True, allow_nan=False))
        return 2 if result['blockers'] else 0
    except (ValueError, TypeError, KeyError, OSError, RecursionError, OverflowError):
        print('Invalid critic input or inaccessible file; see critic/ledger.md.', file=sys.stderr)
        return 1


if __name__ == '__main__':
    sys.exit(main())
