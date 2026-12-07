"""Plan a declared context budget without rewriting text or changing selection mode."""
import argparse
import json
import sys
from consistency import array, obj, read_json, require, token


def integer(value, low=0, high=10**9):
    require(type(value) is int and low <= value <= high, 'invalid integer')
    return value


def plan(data):
    obj(data, ('schema', 'mode', 'window', 'reserved', 'count_method', 'blocks'))
    require(type(data['schema']) is int and data['schema'] == 1, 'unsupported schema')
    require(data['mode'] in ('Light', 'Full'), 'invalid mode')
    window = integer(data['window'], 1)
    obj(data['reserved'], ('host', 'output', 'margin'))
    reserved = sum(integer(v) for v in data['reserved'].values())
    require(data['reserved']['output'] > 0 and data['reserved']['margin'] > 0, 'reserve output and safety margin')
    require(data['count_method'] in ('target_tokenizer', 'estimate'), 'invalid count method')
    rows = {}
    for b in array(data['blocks']):
        obj(b, ('id', 'tokens', 'kind', 'priority', 'depends_on'))
        ident = token(b['id'])
        require(ident not in rows, 'duplicate block')
        integer(b['tokens'], 1)
        integer(b['priority'], 0, 100)
        require(b['kind'] in ('protected', 'optional'), 'invalid block kind')
        deps = [token(x) for x in array(b['depends_on'])]
        require(len(set(deps)) == len(deps), 'duplicate dependency')
        rows[ident] = b
    require(any(b['kind'] == 'protected' for b in rows.values()), 'no protected blocks')
    # Validate entire graph, including optional blocks that may not be selected.
    memo, active = {}, set()
    def closure(ident):
        require(ident in rows, 'unknown dependency')
        require(ident not in active, 'dependency cycle')
        if ident not in memo:
            active.add(ident)
            result = {ident}
            for dep in rows[ident]['depends_on']:
                result |= closure(dep)
            active.remove(ident)
            memo[ident] = result
        return memo[ident]
    for ident in rows:
        closure(ident)
    def cost(ids):
        return sum(rows[i]['tokens'] for i in ids)
    selected = set().union(*(memo[i] for i,b in rows.items() if b['kind'] == 'protected'))
    minimum = cost(selected)
    available = window - reserved
    blocked = minimum > available
    if not blocked:
        for ident in sorted(rows, key=lambda i: (-rows[i]['priority'], i)):
            candidate = selected | memo[ident]
            if cost(candidate) <= available:
                selected = candidate
    return {'schema': 1, 'mode': data['mode'], 'status': 'protected_over_budget' if blocked else 'planned',
            'count_method': data['count_method'], 'available': available, 'protected_tokens': minimum,
            'selected_tokens': cost(selected), 'remaining': available-cost(selected),
            'keep': [i for i in rows if i in selected], 'optional_omit_candidates': [i for i in rows if i not in selected],
            'requires_final_recount': True,
            'limitations': 'Declared blocks and counts only. Estimates are not token guarantees; recount assembled context with target tokenizer including framing. Re-audit semantics and original mode coverage. Never deliver a truncated protected prompt.'}


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('ledger', help='JSON file or - for stdin')
    args = parser.parse_args(argv)
    try:
        result = plan(read_json(args.ledger))
        print(json.dumps(result, indent=2))
        return 1 if result['status'] == 'protected_over_budget' else 0
    except (ValueError, TypeError, KeyError, OSError, RecursionError) as exc:
        print(json.dumps({'error': str(exc)}), file=sys.stderr)
        return 2


if __name__ == '__main__':
    sys.exit(main())
