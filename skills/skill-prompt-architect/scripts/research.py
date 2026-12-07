"""Plan declared research and audit evidence/decision ledgers (no network or LLM calls)."""
import argparse
import datetime as dt
import hashlib
import json
import re
import sys
from pathlib import Path
from urllib.parse import urlsplit

MAX_BYTES = 1024 * 1024
ID = re.compile(r'[A-Za-z0-9][A-Za-z0-9_.:-]{0,95}\Z')
DOMAINS = ('technical', 'scientific', 'repository', 'market', 'environment', 'general')
KINDS = ('official', 'standard', 'paper', 'repository', 'dataset', 'observation', 'user', 'secondary')
PRIMARY = set(KINDS) - {'secondary'}


def require(ok, message):
    if not ok:
        raise ValueError(message)


def shape(value, fields, optional=()):
    require(isinstance(value, dict) and set(fields) <= set(value) <= set(fields) | set(optional),
            'missing or unexpected fields')
    return value


def ident(value):
    require(isinstance(value, str) and ID.fullmatch(value), 'invalid identifier')
    return value


def string(value, limit=600):
    require(isinstance(value, str) and 0 < len(value.strip()) <= limit and len(value) <= limit
            and not any(ord(c) < 32 or ord(c) == 127 for c in value), 'invalid bounded text')
    return value


def array(value, limit=256):
    require(isinstance(value, list) and len(value) <= limit, 'invalid or oversized list')
    return value


def integer(value, low, high):
    require(type(value) is int and low <= value <= high, 'invalid integer bound')
    return value


def boolean(value):
    require(type(value) is bool, 'expected boolean')
    return value


def date(value):
    require(isinstance(value, str) and re.fullmatch(r'\d{4}-\d{2}-\d{2}', value), 'invalid ISO date')
    return dt.date.fromisoformat(value)


def enum(value, options):
    require(isinstance(value, str) and value in options, 'invalid enum value')
    return value


def index(rows, limit=256):
    result = {}
    for row in array(rows, limit):
        require(isinstance(row, dict) and 'id' in row, 'missing record id')
        key = ident(row['id'])
        require(key not in result, 'duplicate record id')
        result[key] = row
    return result


def refs(values, registry, minimum=0):
    values = array(values)
    keys = [ident(v) for v in values]
    require(len(keys) >= minimum and len(keys) == len(set(keys)) and all(k in registry for k in keys),
            'duplicate, missing or dangling reference')
    return keys


def digest(value):
    raw = json.dumps(value, ensure_ascii=True, sort_keys=True, separators=(',', ':'), allow_nan=False)
    return hashlib.sha256(raw.encode('utf-8')).hexdigest()


def read_json(path):
    if path == '-':
        raw = sys.stdin.buffer.read(MAX_BYTES + 1)
    else:
        with Path(path).open('rb') as stream:
            raw = stream.read(MAX_BYTES + 1)
    require(len(raw) <= MAX_BYTES, 'input exceeds 1 MiB')

    def unique(pairs):
        result = {}
        for k, v in pairs:
            require(k not in result, 'duplicate JSON key')
            result[k] = v
        return result

    def nonfinite(_):
        raise ValueError('nonfinite JSON number')

    return json.loads(raw, object_pairs_hook=unique, parse_constant=nonfinite)


def validate_plan(plan):
    shape(plan, ('schema', 'scope', 'domain', 'budget', 'questions'))
    require(type(plan['schema']) is int and plan['schema'] == 1, 'unsupported schema')
    ident(plan['scope'])  # user-approved, non-sensitive project/task alias
    enum(plan['domain'], DOMAINS)
    budget = shape(plan['budget'], ('max_questions', 'max_sources'))
    integer(budget['max_questions'], 1, 64)
    integer(budget['max_sources'], 1, 128)
    questions = index(plan['questions'], 64)
    require(questions, 'research needs at least one question')
    for q in questions.values():
        shape(q, ('id', 'question', 'priority', 'required', 'min_origins', 'primary_required', 'max_age_days'))
        string(q['question'])
        integer(q['priority'], 1, 5)
        boolean(q['required'])
        integer(q['min_origins'], 1, 8)
        boolean(q['primary_required'])
        if q['max_age_days'] is not None:
            integer(q['max_age_days'], 0, 3650)
    return questions


def plan_research(plan):
    questions = validate_plan(plan)
    ordered = sorted(questions.values(), key=lambda q: (not q['required'], -q['priority'], q['id']))
    limit = plan['budget']['max_questions']
    scheduled, deferred = ordered[:limit], ordered[limit:]
    blockers = [q['id'] for q in deferred if q['required']]
    # A source can support multiple questions, so sum of per-question quotas is not a valid lower bound.
    blockers += [q['id'] for q in scheduled if q['required'] and q['min_origins'] > plan['budget']['max_sources']]
    return {'status': 'budget_blocked' if blockers else 'planned', 'plan_sha256': digest(plan),
            'scheduled': [q['id'] for q in scheduled], 'deferred': [q['id'] for q in deferred],
            'blockers': sorted(set(blockers)), 'max_sources': plan['budget']['max_sources'],
            'note': 'Declared question order only; host performs research and checks relevance.'}


def locator(value):
    string(value, 600)
    if value.startswith('https://') or value.startswith('http://'):
        parsed = urlsplit(value)
        require(parsed.hostname and not parsed.username and not parsed.password and not parsed.query
                and not parsed.fragment and not any(c.isspace() for c in value),
                'use a sanitized public URL without credentials, query or fragment')
    else:
        require(re.fullmatch(r'(?:local|test|user|document):[A-Za-z0-9_.:-]{1,96}', value),
                'use an approved alias, not a private path')
    return value


def audit(ledger, today=None):
    today = today or dt.date.today()
    shape(ledger, ('schema', 'plan', 'plan_sha256', 'sources', 'claims', 'decisions'))
    require(type(ledger['schema']) is int and ledger['schema'] == 1, 'unsupported schema')
    plan = ledger['plan']
    questions = validate_plan(plan)
    queue = plan_research(plan)
    require(ledger['plan_sha256'] == queue['plan_sha256'], 'plan fingerprint mismatch')
    sources = index(ledger['sources'], plan['budget']['max_sources'])
    claims = index(ledger['claims'])
    decisions = index(ledger['decisions'], 64)
    locators = set()
    for source in sources.values():
        shape(source, ('id', 'kind', 'origin', 'locator', 'title', 'access', 'observed_on', 'published_on', 'revision'))
        enum(source['kind'], KINDS)
        ident(source['origin'])  # shared upstream origin, not merely a different domain name
        loc = locator(source['locator'])
        require(loc not in locators, 'duplicate source locator; use separate anchors in one source')
        locators.add(loc)
        string(source['title'], 200)
        enum(source['access'], ('inspected', 'unavailable', 'not_inspected'))
        if source['access'] == 'inspected':
            require(date(source['observed_on']) <= today, 'future observation')
            string(source['revision'], 200)
        else:
            require(source['observed_on'] is None and source['revision'] is None, 'uninspected source cannot claim observation or revision')
        if source['published_on'] is not None:
            published = date(source['published_on'])
            require(published <= today and (source['observed_on'] is None or published <= date(source['observed_on'])), 'invalid publication chronology')

    findings, by_claim = [], {}
    by_question = {q: [] for q in questions}
    for cid, claim in claims.items():
        shape(claim, ('id', 'question_id', 'statement', 'material', 'evidence'))
        qid = ident(claim['question_id'])
        require(qid in queue['scheduled'], 'claim refers to unscheduled or unknown question')
        q = questions[qid]
        string(claim['statement'])
        boolean(claim['material'])
        support, oppose, stale_oppose, primary, ignored = set(), set(), set(), False, []
        seen = set()
        for ev in array(claim['evidence'], 128):
            shape(ev, ('source_id', 'anchor', 'stance', 'paraphrase'))
            sid = ident(ev['source_id'])
            require(sid in sources, 'unknown evidence source')
            anchor = string(ev['anchor'], 200)
            stance = enum(ev['stance'], ('supports', 'contradicts', 'context'))
            string(ev['paraphrase'])
            require((sid, anchor, stance) not in seen, 'duplicate evidence anchor')
            seen.add((sid, anchor, stance))
            source = sources[sid]
            if source['access'] != 'inspected':
                ignored.append({'source_id': sid, 'reason': 'not_inspected'})
                continue
            age = q['max_age_days']
            if age is not None and (today - date(source['observed_on'])).days > age:
                ignored.append({'source_id': sid, 'reason': 'stale_observation'})
                if stance == 'contradicts':
                    stale_oppose.add(source['origin'])
                continue
            if stance == 'supports':
                support.add(source['origin'])
                primary = primary or source['kind'] in PRIMARY
            elif stance == 'contradicts':
                oppose.add(source['origin'])
        if oppose:
            status = 'contested' if support else 'contradicted'
        elif stale_oppose:
            status = 'needs_revalidation'
        elif len(support) >= q['min_origins'] and (primary or not q['primary_required']):
            status = 'supported_attestation'
        else:
            status = 'insufficient'
        by_claim[cid] = {'id': cid, 'question_id': qid, 'status': status,
                         'support_origins': sorted(support), 'contradicting_origins': sorted(oppose),
                         'stale_contradicting_origins': sorted(stale_oppose),
                         'primary_support': primary, 'ignored': ignored}
        by_question[qid].append(cid)
        if status != 'supported_attestation':
            findings.append({'code': 'claim_' + status, 'id': cid})

    question_results = []
    blockers = set(queue['blockers'])
    for qid, q in questions.items():
        material = [cid for cid in by_question[qid] if claims[cid]['material']]
        resolved = bool(material) and all(by_claim[cid]['status'] == 'supported_attestation' for cid in material)
        state = 'deferred' if qid in queue['deferred'] else ('supported_attestation' if resolved else 'unresolved')
        question_results.append({'id': qid, 'status': state, 'required': q['required'], 'material_claims': material})
        if q['required'] and not resolved:
            blockers.add(qid)
    decision_results = []
    for did, decision in decisions.items():
        shape(decision, ('id', 'question_ids', 'requirement_ids', 'alternatives', 'selected', 'rationale', 'risks', 'validation'))
        qids = refs(decision['question_ids'], questions, 1)
        # Requirement IDs refer to an external user requirements registry, not validated here.
        rids = [ident(r) for r in array(decision['requirement_ids'])]
        require(rids and len(rids) == len(set(rids)), 'missing or duplicate requirement ids')
        alternatives = index(decision['alternatives'], 16)
        require(len(alternatives) >= 2, 'compare at least two alternatives, including status quo if applicable')
        string(decision['rationale'])
        string(decision['validation'])
        for risk in array(decision['risks'], 32):
            string(risk)
        valid = {}
        for aid, alt in alternatives.items():
            shape(alt, ('id', 'label', 'disposition', 'rationale', 'claim_ids'))
            string(alt['label'], 200)
            enum(alt['disposition'], ('viable', 'rejected', 'unknown'))
            string(alt['rationale'])
            links = refs(alt['claim_ids'], claims)
            require(all(claims[c]['question_id'] in qids for c in links), 'decision evidence outside linked questions')
            valid[aid] = bool(links) and all(by_claim[c]['status'] == 'supported_attestation' for c in links)
        selected = decision['selected']
        if selected is None:
            state = 'deferred'
        else:
            ident(selected)
            require(selected in alternatives, 'selected alternative does not exist')
            state = 'review_ready_attestation' if (alternatives[selected]['disposition'] == 'viable'
                     and valid[selected] and not any(q in blockers for q in qids)
                     and all(any(r['id'] == q and r['status'] == 'supported_attestation' for r in question_results) for q in qids)
                     and all(a['disposition'] != 'unknown' and valid[aid] for aid, a in alternatives.items())) else 'unresolved'
        if state != 'review_ready_attestation':
            findings.append({'code': 'decision_' + state, 'id': did})
        decision_results.append({'id': did, 'selected': selected, 'status': state})
    status = 'blocked' if blockers or any(d['status'] == 'unresolved' for d in decision_results) else ('partial' if findings or any(q['status'] != 'supported_attestation' for q in question_results) else 'review_ready_attestation')
    return {'status': status, 'plan_sha256': queue['plan_sha256'], 'ledger_sha256': digest(ledger),
            'as_of': today.isoformat(), 'questions': question_results, 'claims': list(by_claim.values()),
            'decisions': decision_results, 'blockers': sorted(blockers), 'findings': findings,
            'note': 'Checks declared provenance and relationships only; not source authenticity, independence, semantics or truth.'}


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest='command', required=True)
    for cmd in ('plan', 'audit'):
        p = sub.add_parser(cmd)
        p.add_argument('ledger', help='JSON file or - for stdin')
    args = parser.parse_args(argv)
    try:
        data = read_json(args.ledger)
        result = plan_research(data) if args.command == 'plan' else audit(data)
        print(json.dumps(result, indent=2, ensure_ascii=True, allow_nan=False))
        return 2 if result['status'] in ('blocked', 'budget_blocked') else 0
    except (ValueError, TypeError, KeyError, OSError, RecursionError):
        # Do not echo user-supplied input or private paths into logs.
        print('Invalid research input or inaccessible file; see research/ledger.md.', file=sys.stderr)
        return 1


if __name__ == '__main__':
    sys.exit(main())
