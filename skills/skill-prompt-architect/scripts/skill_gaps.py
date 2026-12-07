"""Rank declared external skill candidates for explicit gaps; never search or install."""
import argparse
import json
import re
import sys
from consistency import array, obj, read_json, require, token

REPO = re.compile(r'[A-Za-z0-9][A-Za-z0-9-]{0,38}/[A-Za-z0-9][A-Za-z0-9_.-]{0,99}\Z')
NAME = re.compile(r'[a-z0-9]+(?:-[a-z0-9]+)*\Z')
REVISION = re.compile(r'[0-9a-f]{40}\Z')
PATH = re.compile(r'(?:[A-Za-z0-9_-][A-Za-z0-9_.-]*/)*SKILL\.md\Z')


def name(value):
    require(isinstance(value, str) and len(value) <= 64 and NAME.fullmatch(value), 'invalid skill name')
    return value


def ids(values):
    result = [token(i) for i in array(values)]
    require(len(set(result)) == len(result), 'duplicate identifier')
    return set(result)


def assess(data):
    obj(data, ('schema', 'mode', 'inventory_complete', 'installed', 'gaps', 'candidates'))
    require(type(data['schema']) is int and data['schema'] == 1, 'unsupported schema')
    require(data['mode'] in ('Light', 'Full'), 'invalid mode')
    require(type(data['inventory_complete']) is bool, 'invalid inventory status')
    installed = {name(i) for i in array(data['installed'], 2048)}
    gaps = {}
    for g in array(data['gaps']):
        obj(g, ('id', 'importance', 'fallback'))
        ident = token(g['id'])
        require(ident not in gaps, 'duplicate gap')
        require(g['importance'] in ('required', 'optional'), 'invalid importance')
        token(g['fallback'])
        gaps[ident] = g
    results, seen = [], set()
    for c in array(data['candidates']):
        obj(c, ('repo', 'name', 'revision', 'path', 'review', 'covers', 'evidence', 'risks'))
        repo, skill = c['repo'], name(c['name'])
        require(isinstance(repo, str) and REPO.fullmatch(repo), 'invalid GitHub owner/repo')
        require(repo.split('/')[1] not in ('.','..'), 'invalid repo')
        rev, path = c['revision'], c['path']
        require(rev is None or isinstance(rev, str) and REVISION.fullmatch(rev), 'invalid pinned commit')
        require(path is None or isinstance(path, str) and len(path) <= 300 and PATH.fullmatch(path), 'invalid entry path')
        key = (repo.lower(), skill, rev, path)
        require(key not in seen, 'duplicate candidate')
        seen.add(key)
        require(c['review'] in ('unreviewed', 'reviewed', 'blocked'), 'invalid review state')
        covers = ids(c['covers'])
        require(covers <= set(gaps), 'unknown gap')
        risks = sorted(ids(c['risks']))
        evidence = {}
        for e in array(c['evidence']):
            obj(e, ('gap', 'line_start', 'line_end'))
            gap = token(e['gap'])
            require(gap in covers and gap not in evidence, 'invalid evidence gap')
            start,end = e['line_start'],e['line_end']
            require(type(start) is int and type(end) is int and 1 <= start <= end <= 100000, 'invalid evidence lines')
            evidence[gap] = (start,end)
        reasons = []
        if not data['inventory_complete']: reasons.append('inventory_incomplete')
        if skill in installed: reasons.append('installed_name_collision')
        if c['review'] != 'reviewed': reasons.append('review_not_complete')
        if not rev or not path: reasons.append('revision_or_path_missing')
        if not covers: reasons.append('no_relevant_gap')
        if set(evidence) != covers: reasons.append('missing_gap_evidence')
        if risks: reasons.append('unresolved_risks')
        eligible = not reasons
        results.append({'repo':repo,'name':skill,'revision':rev,'path':path,'covers':sorted(covers),
                        'source_url': f'https://github.com/{repo}/blob/{rev}/{path}' if rev and path else f'https://github.com/{repo}',
                        'status':'review_candidate' if eligible else 'not_ready', 'reasons':reasons,'risks':risks,
                        'required_coverage':sum(gaps[g]['importance']=='required' for g in covers),
                        # Structured argv is a display-only suggestion, not executed. No yes, global, or all flag.
                        'install_argv': ['npx','skills','add',f'{repo}@{rev}','--skill',skill] if eligible else None})
    # The CLI selects by skill name, not entry path. Do not suggest ambiguous commands.
    by_source = {}
    for row in results:
        key = (row['repo'].lower(), row['name'], row['revision'])
        by_source.setdefault(key, []).append(row)
    for group in by_source.values():
        if len({row['path'] for row in group}) > 1:
            for row in group:
                row['reasons'].append('ambiguous_source_skill_name')
                row['status'] = 'not_ready'
                row['install_argv'] = None
    results.sort(key=lambda r:(r['status']!='review_candidate',-r['required_coverage'],-len(r['covers']),r['repo'].lower(),r['name'],r['revision'] or '',r['path'] or ''))
    proposed = set().union(*(set(r['covers']) for r in results if r['status']=='review_candidate'))
    return {'schema':1,'mode':data['mode'],'candidates':results,'gaps_still_uninstalled':sorted(gaps),
            'gaps_without_reviewed_candidate':sorted(set(gaps)-proposed), 'fallbacks':{i:g['fallback'] for i,g in gaps.items()},
            'limitations':'Declared inspection evidence only, not independently verified. No network, installation, activation, or trust certification. Recheck exact pinned source and auxiliary files before user-approved installation; rediscover actual host availability afterward.'}


def main(argv=None):
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('ledger',help='JSON file or - for stdin')
    args=parser.parse_args(argv)
    try:
        print(json.dumps(assess(read_json(args.ledger)),indent=2))
        return 0
    except (ValueError,TypeError,KeyError,OSError) as exc:
        print(json.dumps({'error':str(exc)}),file=sys.stderr)
        return 2


if __name__=='__main__':
    sys.exit(main())
