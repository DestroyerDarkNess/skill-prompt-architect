"""Audit a declared requirements baseline and its prompt handoff; no network or LLM calls."""
import argparse
import json
import sys
from collections import Counter

from research import (array, boolean, digest, enum, ident, index, integer,
                      read_json, refs, require, shape, string)

KINDS = ('explicit', 'derived', 'optional', 'exclusion')
ACTIVE = {'required', 'approved'}


def text(value, limit=16000):
    require(isinstance(value, str) and 0 < len(value.strip()) <= limit
            and len(value) <= limit and all(ord(c) >= 32 or c in '\n\r\t' for c in value)
            and '\x7f' not in value, 'invalid bounded text')
    return value


def anchor_list(values, sources, minimum=0, kinds=None):
    result = []
    for a in array(values, 64):
        shape(a, ('source_id', 'start', 'end', 'quote'))
        sid = ident(a['source_id'])
        require(sid in sources, 'unknown source')
        source = sources[sid]
        require(kinds is None or source['kind'] in kinds, 'invalid source role')
        raw = source['text']
        start = integer(a['start'], 0, len(raw))
        end = integer(a['end'], start + 1, len(raw))
        require(text(a['quote']) == raw[start:end], 'source span mismatch')
        key = (sid, start, end)
        require(key not in result, 'duplicate source span')
        result.append(key)
    require(len(result) >= minimum, 'missing source span')
    return result


def baseline(data):
    shape(data, ('schema', 'brief', 'brief_sha256', 'requirements', 'nonrequirements',
                 'ambiguities', 'conflicts'))
    require(type(data['schema']) is int and data['schema'] == 1, 'unsupported schema')
    brief = shape(data['brief'], ('scope', 'inputs'))
    ident(brief['scope'])
    require(data['brief_sha256'] == digest(brief), 'brief fingerprint mismatch')
    sources = index(brief['inputs'], 128)
    require(sources, 'empty brief')
    for s in sources.values():
        shape(s, ('id', 'kind', 'text'))
        enum(s['kind'], ('request', 'confirmation', 'context'))
        text(s['text'])
    require(any(s['kind'] == 'request' for s in sources.values()), 'no user request')
    reqs = index(data['requirements'])
    require(reqs, 'no requirements')
    findings = []
    covered = set()
    parents = {}

    def finding(code, key):
        findings.append({'code': code, 'id': key})

    for rid, r in reqs.items():
        shape(r, ('id', 'statement', 'kind', 'disposition', 'anchors', 'parents',
                  'rationale', 'authorization', 'acceptance'))
        string(r['statement'], 1200)
        string(r['rationale'], 1200)
        kind = enum(r['kind'], KINDS)
        state = enum(r['disposition'], ('required', 'approved', 'deferred', 'excluded'))
        pids = refs(r['parents'], reqs)
        require(rid not in pids, 'self derivation')
        parents[rid] = pids
        anchors = anchor_list(r['anchors'], sources, kinds={'request', 'confirmation', 'context'})
        auth = anchor_list(r['authorization'], sources, kinds={'confirmation', 'request'})
        covered.update(s for s, _, _ in anchors + auth)
        criteria = array(r['acceptance'], 32)
        for c in criteria:
            string(c, 1200)
        require(len(criteria) == len(set(criteria)), 'duplicate acceptance criterion')
        if kind in ('explicit', 'exclusion'):
            require(not pids and not auth, 'explicit or exclusion cannot be derived or separately authorized')
            require(any(sources[s]['kind'] in ('request', 'confirmation') for s, _, _ in anchors), 'missing user anchor')
            require(state == ('required' if kind == 'explicit' else 'excluded'), 'explicit requirement or exclusion changed')
        elif kind == 'derived':
            require(state == 'required' and pids and not auth, 'invalid derived requirement')
            if any(reqs[p]['disposition'] not in ACTIVE for p in pids):
                finding('derivation_outside_active_scope', rid)
        else:
            require(state in ('approved', 'deferred'), 'optional cannot become mandatory silently')
            require(anchors or pids, 'optional needs origin')
            require(bool(auth) == (state == 'approved'), 'optional approval must have user anchor')
            # Approval text is inspected by the host; an anchor alone does not prove consent.
        if state in ACTIVE and not criteria:
            finding('missing_acceptance', rid)
        if state not in ACTIVE and criteria:
            finding('inactive_acceptance', rid)

    visiting, visited = set(), set()
    def walk(rid):
        require(rid not in visiting, 'cyclic requirement derivation')
        if rid in visited:
            return
        visiting.add(rid)
        for p in parents[rid]:
            walk(p)
        visiting.remove(rid)
        visited.add(rid)
    for rid in reqs:
        walk(rid)

    ambiguities = index(data['ambiguities'], 128)
    ambiguity_results = []
    for aid, a in ambiguities.items():
        shape(a, ('id', 'question', 'requirement_ids', 'impact', 'options', 'resolution'))
        string(a['question'], 1200)
        refs(a['requirement_ids'], reqs, 1)
        impact = enum(a['impact'], ('blocking', 'reversible'))
        options = index(a['options'], 16)
        require(len(options) >= 2, 'ambiguity needs alternatives')
        for opt in options.values():
            shape(opt, ('id', 'description'))
            string(opt['description'], 1200)
        res = shape(a['resolution'], ('kind', 'selected', 'rationale', 'anchors'))
        k = enum(res['kind'], ('unresolved', 'user_confirmed', 'assumption'))
        string(res['rationale'], 1200)
        if k == 'unresolved':
            require(res['selected'] is None and res['anchors'] == [], 'unresolved ambiguity cannot select option')
            if impact == 'blocking':
                finding('blocking_ambiguity', aid)
            else:
                finding('unresolved_reversible_ambiguity', aid)
        else:
            require(ident(res['selected']) in options, 'unknown ambiguity option')
            if k == 'user_confirmed':
                covered.update(s for s, _, _ in anchor_list(res['anchors'], sources, 1, {'confirmation', 'request'}))
            else:
                require(res['anchors'] == [], 'assumption cannot claim user confirmation')
                if impact == 'blocking':
                    finding('blocking_assumption', aid)
        ambiguity_results.append({'id': aid, 'impact': impact, 'resolution': k, 'selected': res['selected']})

    conflicts = index(data['conflicts'], 128)
    for cid, c in conflicts.items():
        shape(c, ('id', 'requirement_ids', 'description', 'resolution', 'rationale', 'anchors'))
        refs(c['requirement_ids'], reqs, 2)
        string(c['description'], 1200)
        string(c['rationale'], 1200)
        resolution = enum(c['resolution'], ('unresolved', 'compatible', 'user_confirmed'))
        if resolution == 'unresolved':
            require(c['anchors'] == [], 'unresolved conflict cannot claim confirmation')
            finding('unresolved_conflict', cid)
        elif resolution == 'user_confirmed':
            covered.update(s for s, _, _ in anchor_list(c['anchors'], sources, 1, {'confirmation', 'request'}))
        else:
            require(c['anchors'] == [], 'compatibility is an agent assessment')
    for item in array(data['nonrequirements'], 128):
        shape(item, ('source_id', 'reason'))
        sid = ident(item['source_id'])
        require(sid in sources and sid not in covered, 'invalid or duplicate nonrequirement')
        string(item['reason'])
        covered.add(sid)
    for sid in sources:
        if sid not in covered:
            finding('unclassified_input', sid)

    active = [rid for rid, r in reqs.items() if r['disposition'] in ACTIVE]
    require(active, 'no active requirements')
    counts = Counter(r['kind'] for r in reqs.values())
    # Unresolved reversible ambiguities need disclosure; all other findings block.
    blocking = [f for f in findings if f['code'] != 'unresolved_reversible_ambiguity']
    status = 'blocked' if blocking else ('conditional_attestation' if findings or any(a['resolution'] == 'assumption' for a in ambiguity_results) else 'review_ready_attestation')
    return {'status': status, 'scope': brief['scope'], 'brief_sha256': digest(brief),
            'baseline_sha256': digest(data), 'active_ids': active,
            'deferred_ids': [rid for rid, r in reqs.items() if r['disposition'] == 'deferred'],
            'excluded_ids': [rid for rid, r in reqs.items() if r['disposition'] == 'excluded'],
            'counts': dict(counts), 'ambiguities': ambiguity_results, 'findings': findings,
            'note': 'Declared classifications and exact source spans only; not semantic completeness, necessity, consent or truth.'}


def handoff(data):
    shape(data, ('schema', 'baseline', 'baseline_sha256', 'mode', 'prompt', 'prompt_sha256', 'mappings', 'exclusion_guards', 'disclosed_ambiguities'))
    require(type(data['schema']) is int and data['schema'] == 1, 'unsupported schema')
    report = baseline(data['baseline'])
    require(report['baseline_sha256'] == data['baseline_sha256'], 'baseline changed')
    enum(data['mode'], ('Light', 'Full'))
    prompt = text(data['prompt'], 300000)
    require(digest(prompt) == data['prompt_sha256'], 'prompt changed')
    reqs = index(data['baseline']['requirements'])
    mappings = {}
    findings = list(report['findings'])
    for row in array(data['mappings']):
        shape(row, ('requirement_id', 'instructions', 'acceptance'))
        rid = ident(row['requirement_id'])
        require(rid in reqs and rid not in mappings, 'unknown or duplicate mapping')
        mappings[rid] = row
        for fragment in array(row['instructions'], 32):
            require(text(fragment, 16000) in prompt, 'prompt instruction fragment not found')
        criteria = set()
        for entry in array(row['acceptance'], 32):
            shape(entry, ('criterion', 'fragment'))
            criterion = string(entry['criterion'], 1200)
            require(criterion in reqs[rid]['acceptance'] and criterion not in criteria, 'unknown or duplicate criterion mapping')
            require(text(entry['fragment']) in prompt, 'prompt acceptance fragment not found')
            criteria.add(criterion)
        if rid not in report['active_ids']:
            findings.append({'code': 'inactive_requirement_mapped', 'id': rid})
        elif not row['instructions'] or criteria != set(reqs[rid]['acceptance']):
            findings.append({'code': 'incomplete_mapping', 'id': rid})
    for rid in report['active_ids']:
        if rid not in mappings:
            findings.append({'code': 'missing_mapping', 'id': rid})
    guards = set()
    for row in array(data['exclusion_guards']):
        shape(row, ('requirement_id', 'fragment'))
        rid = ident(row['requirement_id'])
        require(rid in report['excluded_ids'] and rid not in guards, 'unknown or duplicate exclusion guard')
        require(text(row['fragment']) in prompt, 'exclusion fragment not found')
        guards.add(rid)
    for rid in report['excluded_ids']:
        if rid not in guards:
            findings.append({'code': 'missing_exclusion_guard', 'id': rid})
    ambiguities = index(data['baseline']['ambiguities'])
    disclosed = set()
    for row in array(data['disclosed_ambiguities']):
        shape(row, ('ambiguity_id', 'fragment'))
        aid = ident(row['ambiguity_id'])
        require(aid in ambiguities and aid not in disclosed, 'unknown or duplicate ambiguity disclosure')
        require(text(row['fragment']) in prompt, 'disclosure fragment not found')
        disclosed.add(aid)
    for a in report['ambiguities']:
        if a['resolution'] in ('assumption', 'unresolved') and a['id'] not in disclosed:
            findings.append({'code': 'undisclosed_ambiguity', 'id': a['id']})
    status = 'blocked' if any(f['code'] != 'unresolved_reversible_ambiguity' for f in findings) else report['status']
    return {'status': status, 'baseline_sha256': report['baseline_sha256'], 'prompt_sha256': data['prompt_sha256'],
            'mode': data['mode'], 'active_count': len(report['active_ids']), 'mapped_count': len(mappings), 'findings': findings,
            'note': 'Exact fragment presence and declared traceability only; host must audit meaning, exclusions, acceptance quality and mode compliance.'}


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest='command', required=True)
    for cmd in ('baseline', 'handoff'):
        p = sub.add_parser(cmd)
        p.add_argument('ledger', help='JSON file or - for stdin')
    args = parser.parse_args(argv)
    try:
        data = read_json(args.ledger)
        result = baseline(data) if args.command == 'baseline' else handoff(data)
        print(json.dumps(result, indent=2, ensure_ascii=True, allow_nan=False))
        return 2 if result['status'] == 'blocked' else 0
    except (ValueError, TypeError, KeyError, OSError, RecursionError):
        print('Invalid requirements input or inaccessible file; see requirements/ledger.md.', file=sys.stderr)
        return 1


if __name__ == '__main__':
    sys.exit(main())
