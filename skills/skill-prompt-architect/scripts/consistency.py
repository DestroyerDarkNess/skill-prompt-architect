"""Audit a declared semantic ledger; does not interpret natural language or verify sources."""
import argparse
import datetime as dt
import json
import math
import re
import sys
from pathlib import Path

MAX_BYTES = 1024 * 1024
TOKEN = re.compile(r'[A-Za-z0-9][A-Za-z0-9_.:-]{0,95}\Z')
CATEGORIES = ('intent', 'semantics', 'feasibility', 'dependencies', 'scope', 'security', 'acceptance', 'evidence')


def require(ok, message):
    if not ok:
        raise ValueError(message)


def token(value):
    require(isinstance(value, str) and TOKEN.fullmatch(value), 'invalid identifier')
    return value


def obj(value, required, optional=()):
    require(isinstance(value, dict), 'expected object')
    require(set(required) <= set(value) <= set(required) | set(optional), 'missing or unexpected fields')
    return value


def array(value, limit=256):
    require(isinstance(value, list) and len(value) <= limit, 'invalid or oversized array')
    return value


def date(value):
    require(isinstance(value, str) and re.fullmatch(r'\d{4}-\d{2}-\d{2}', value), 'expected ISO date')
    return dt.date.fromisoformat(value)


def read_json(path):
    if path == '-':
        raw = sys.stdin.buffer.read(MAX_BYTES + 1)
    else:
        with Path(path).open('rb') as handle:
            raw = handle.read(MAX_BYTES + 1)
    require(len(raw) <= MAX_BYTES, 'input exceeds 1 MiB')
    def unique(pairs):
        result = {}
        for key, value in pairs:
            require(key not in result, 'duplicate JSON key')
            result[key] = value
        return result
    return json.loads(raw, object_pairs_hook=unique, parse_constant=lambda _: require(False, 'nonfinite JSON number'))


def constraint(item):
    token(item['key'])
    op, value = item['op'], item['value']
    require(op in ('eq', 'ge', 'le'), 'unknown comparison')
    numeric = type(value) in (int, float)
    require((numeric and abs(value) <= 10**15 and math.isfinite(value)) or type(value) is bool or (isinstance(value, str) and TOKEN.fullmatch(value)), 'invalid constraint value')
    require(op == 'eq' or numeric, 'bounds must be numeric')
    return item['key'], op, value


def same_type(a, b):
    return type(a) is type(b) or (type(a) in (int, float) and type(b) in (int, float))


def compatible(a, b):
    if a[0] != b[0]:
        return True
    _, ao, av = a
    _, bo, bv = b
    if not same_type(av, bv):
        return False
    if ao == bo == 'eq':
        return av == bv
    if ao == 'eq':
        return av >= bv if bo == 'ge' else av <= bv
    if bo == 'eq':
        return compatible(b, a)
    if ao == bo:
        return True
    return av <= bv if ao == 'ge' else bv <= av


def implies(a, b):
    if a[0] != b[0] or not same_type(a[2], b[2]):
        return False
    _, ao, av = a
    _, bo, bv = b
    if ao == 'eq':
        return compatible(a, b)
    if ao == bo == 'ge':
        return av >= bv
    if ao == bo == 'le':
        return av <= bv
    return False


def audit(ledger, today=None):
    today = today or dt.datetime.now(dt.timezone.utc).date()
    obj(ledger, ('schema', 'requirements', 'directives', 'acceptance', 'facts', 'review'))
    require(type(ledger['schema']) is int and ledger['schema'] == 1, 'unsupported ledger schema')
    findings = []
    seen = set()
    def emit(code, severity, *ids):
        findings.append({'code': code, 'severity': severity, 'ids': list(ids)})
    def identity(row):
        ident = token(row['id'])
        require(ident not in seen, 'duplicate ledger ID')
        seen.add(ident)
        token(row['anchor'])
        return ident
    reqs = {}
    for row in array(ledger['requirements']):
        obj(row, ('id', 'anchor', 'key', 'op', 'value'))
        reqs[identity(row)] = constraint(row)
    require(reqs, 'at least one requirement is necessary')
    active = {}
    checks = {}
    for section, result in [('directives', active), ('acceptance', checks)]:
        for row in array(ledger[section]):
            obj(row, ('id', 'anchor', 'key', 'op', 'value', 'links'), ('origin',) if section == 'directives' else ())
            ident = identity(row)
            c = constraint(row)
            links = array(row['links'], 64)
            require(all(token(x) in reqs for x in links), 'unknown requirement link')
            require(len(links) == len(set(links)), 'duplicate requirement link')
            if section == 'directives':
                origin = row.get('origin')
                require(origin in ('required', 'necessary', 'default', 'optional'), 'directive origin required')
                if origin == 'optional':
                    continue  # Explicitly unimplemented work, not part of the contract.
                if not links:
                    emit('untraced_active_directive', 'warning' if origin == 'default' else 'error', ident)
            elif not links:
                emit('untraced_acceptance', 'warning', ident)
            result[ident] = (c, links)
    all_constraints = list(reqs.items()) + [(i, v[0]) for i, v in active.items()]
    for i, (aid, a) in enumerate(all_constraints):
        for bid, b in all_constraints[i+1:]:
            if not compatible(a, b):
                emit('contradictory_constraints', 'error', aid, bid)
    for rid, r in reqs.items():
        for section, values in [('directive', active), ('acceptance', checks)]:
            related = [(i, c) for i, (c, links) in values.items() if rid in links]
            for i, c in related:
                if c[0] == r[0] and not compatible(c, r):
                    emit('conflicting_' + section, 'error', rid, i)
                elif c[0] == r[0] and not implies(c, r):
                    emit('weak_' + section, 'error', rid, i)
            if not any(implies(c, r) for _, c in related):
                emit('missing_' + section + '_coverage', 'error', rid)
    for fid in array(ledger['facts']):
        obj(fid, ('id', 'anchor', 'status'), ('checked_on', 'expires_on', 'evidence_ref'))
        ident = identity(fid)
        require(fid['status'] in ('observed', 'assumed', 'unverified', 'deprecated'), 'invalid fact status')
        if fid['status'] == 'deprecated':
            emit('deprecated_fact', 'error', ident)
        elif fid['status'] != 'observed':
            emit('unverified_fact', 'warning', ident)
        else:
            require(all(k in fid for k in ('checked_on', 'expires_on', 'evidence_ref')), 'observed fact needs evidence and dates')
            token(fid['evidence_ref'])
            checked, expires = date(fid['checked_on']), date(fid['expires_on'])
            require(checked <= today and expires >= checked, 'invalid fact dates')
            if today > expires:
                emit('stale_fact', 'warning', ident)
    reviews = ledger['review']
    require(isinstance(reviews, dict) and set(reviews) <= set(CATEGORIES), 'unknown review category')
    for category in CATEGORIES:
        row = reviews.get(category)
        if row is None:
            emit('review_missing', 'warning', category)
            continue
        obj(row, ('status', 'anchor'))
        token(row['anchor'])
        require(row['status'] in ('pass', 'fail', 'uncertain', 'not_applicable'), 'invalid review status')
        if row['status'] in ('fail', 'uncertain'):
            emit('semantic_review_' + row['status'], 'error' if row['status'] == 'fail' else 'warning', category)
    status = 'fail' if any(x['severity'] == 'error' for x in findings) else 'review_required' if findings else 'declared_checks_pass'
    return {'schema': 1, 'status': status, 'findings': findings, 'counts': {'requirements': len(reqs), 'active_directives': len(active), 'acceptance': len(checks)}, 'limitations': 'Declared ledger only; no natural-language interpretation, source verification, or proof of downstream compliance.'}


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('ledger', help='JSON file or - for stdin')
    args = parser.parse_args(argv)
    try:
        result = audit(read_json(args.ledger))
        print(json.dumps(result, ensure_ascii=False, indent=2))
        return 1 if result['status'] == 'fail' else 3 if result['status'] == 'review_required' else 0
    except (ValueError, TypeError, KeyError, OSError, OverflowError) as exc:
        print(json.dumps({'error': str(exc)}), file=sys.stderr)
        return 2


if __name__ == '__main__':
    sys.exit(main())
