#!/usr/bin/env python3
"""Frozen candidate optimization with independent confirmation. No LLM calls or source edits."""
import argparse
import sys
from pathlib import Path
from fractions import Fraction
import benchmark as bm

MIN_PAIRS = 3
MAX_VARIANTS = 8
OBJECTIVES = {'required-correctness', *bm.METRICS}


def pair_ids(values):
    bm.require(isinstance(values, list) and MIN_PAIRS <= len(values) <= 64, 'need 3–64 predeclared pairs per split')
    ids = [bm.identifier(v) for v in values]
    bm.require(len(set(ids)) == len(ids), 'duplicate pair ID')
    return sorted(ids)


def independent(a, b):
    keys = set(a) - {'harness_sha256', 'checks_sha256'}
    bm.require(all(a[k] == b[k] for k in keys), 'development and holdout controls differ outside harness/checks')
    bm.require(a['harness_sha256'] != b['harness_sha256'] and a['checks_sha256'] != b['checks_sha256'], 'holdout requires a distinct harness and check specification')


def freeze(path):
    """Freeze prompt bytes, reviewed scope attestations, case controls and pair IDs."""
    path = Path(path).resolve()
    m = bm.load(path)
    bm.fields(m, ('mode','baseline','variants','development_case','holdout_case','development_pairs','holdout_pairs','objective'), ('min_improvement_percent',))
    bm.require(m['mode'] in ('Light','Full'), 'fix one generation engine before optimization')
    objective = m['objective']
    bm.require(isinstance(objective, str) and objective in OBJECTIVES, 'invalid objective')
    threshold = m.get('min_improvement_percent', 10)
    bm.require(type(threshold) is int and 1 <= threshold <= 100, 'invalid resource threshold')
    bm.require(isinstance(m['variants'], list) and 1 <= len(m['variants']) <= MAX_VARIANTS, 'need 1–8 candidates')
    records = {}
    digests = set()
    for v in [m['baseline'], *m['variants']]:
        bm.fields(v, ('id','prompt_file','reviewed'))
        key = bm.identifier(v['id'])
        bm.require(key not in records and v['reviewed'] is True, 'duplicate variant or missing scope/engine review')
        p = bm.child(path.parent, v['prompt_file'])
        digest, size = bm.file_hash(p)
        bm.require(size > 0 and digest not in digests, 'empty or duplicate prompt')
        records[key] = digest
        digests.add(digest)
    splits = {}
    for split in ('development','holdout'):
        control, checks = bm.case_spec(bm.child(path.parent, m[split+'_case']))
        splits[split] = {'control': control, 'checks': {c['id']:c['required'] for c in checks}, 'pairs': pair_ids(m[split+'_pairs'])}
    independent(splits['development']['control'], splits['holdout']['control'])
    bm.require(not set(splits['development']['pairs']) & set(splits['holdout']['pairs']), 'development and holdout pair IDs overlap')
    plan = {'schema':1,'kind':'optimization-plan','mode':m['mode'],'baseline':m['baseline']['id'], 'variants':records, 'splits':splits,'objective':objective,'min_improvement_percent':threshold}
    return {'plan':plan,'sha256':bm.sha(bm.canonical(plan))}


def validate_plan(envelope):
    bm.fields(envelope, ('plan','sha256'))
    p = envelope['plan']
    bm.require(envelope['sha256'] == bm.sha(bm.canonical(p)), 'plan digest mismatch')
    bm.fields(p, ('schema','kind','mode','baseline','variants','splits','objective','min_improvement_percent'))
    bm.require(type(p['schema']) is int and p['schema']==1 and p['kind']=='optimization-plan' and p['mode'] in ('Light','Full'), 'invalid plan schema')
    bm.require(isinstance(p['variants'],dict) and 2 <= len(p['variants']) <= MAX_VARIANTS+1 and p['baseline'] in p['variants'], 'invalid variants')
    bm.require(all(bm.identifier(k) and isinstance(v,str) and bm.DIGEST.fullmatch(v) for k,v in p['variants'].items()) and len(set(p['variants'].values()))==len(p['variants']), 'invalid variant hashes')
    bm.require(p['objective'] in OBJECTIVES and type(p['min_improvement_percent']) is int and 1<=p['min_improvement_percent']<=100, 'invalid objective')
    bm.fields(p['splits'], ('development','holdout'))
    for split in p['splits'].values():
        bm.fields(split, ('control','checks','pairs'))
        pair_ids(split['pairs'])
        bm.require(isinstance(split['checks'],dict) and any(split['checks'].values()) and all(bm.identifier(k) and type(v) is bool for k,v in split['checks'].items()), 'invalid checks')
    a,b=p['splits']['development'],p['splits']['holdout']
    independent(a['control'],b['control'])
    bm.require(not set(a['pairs']) & set(b['pairs']), 'overlapping pair IDs')
    return p


def read_groups(path):
    path = Path(path).resolve()
    m = bm.load(path)
    bm.require(isinstance(m,dict), 'expected variant-to-report-list mapping')
    result = {}
    for key, files in m.items():
        bm.identifier(key)
        bm.require(isinstance(files,list) and 1 <= len(files)<=64, 'invalid report list')
        result[key] = [bm.load(bm.child(path.parent, f)) for f in files]
    return result


def validate_groups(p, split, groups, expected):
    bm.require(set(groups)==set(expected), 'missing or unexpected variant group; no discarded trials')
    spec=p['splits'][split]
    seen=set()
    for variant,runs in groups.items():
        bm.require(len(runs)==len(spec['pairs']) and {r['pair'] for r in runs}==set(spec['pairs']), 'missing or duplicate trials')
        for r in runs:
            bm.validate_run(r)
            bm.require(r['run_id'] not in seen, 'duplicate run ID')
            seen.add(r['run_id'])
            bm.require(r['variant']==variant and r['mode']==p['mode'] and r['prompt_sha256']==p['variants'][variant], 'variant, mode or frozen prompt mismatch')
            bm.require(r['control']==spec['control'] and {c['id']:c['required'] for c in r['checks']}==spec['checks'], 'unmatched frozen controls or checks')
    return seen


def score(p, baseline, candidate):
    comp=bm.compare(baseline,candidate)
    # Every declared check must be observed; do not trade away optional successes either.
    if any(not r['unchanged'] or any(c['status'] not in ('pass','fail') for c in r['checks']) for r in baseline+candidate):
        return None,'incomplete-or-mutated-evidence'
    if any(c['candidate']=='fail' and (c['required'] or c['baseline']=='pass') for pair in comp['pairs'] for c in pair['checks']):
        return None,'failed-required-check-or-regression'
    if p['objective']=='required-correctness':
        n=sum(len(pair['improvements']) for pair in comp['pairs'])
        return (Fraction(n),'improved-required-checks') if n else (None,'no-measured-correctness-improvement')
    # Resource optimization is meaningful only against a functionally passing baseline.
    if any(c['required'] and c['status']!='pass' for r in baseline for c in r['checks']):
        return None,'baseline-not-functionally-passing'
    key=p['objective']
    lookup={r['pair']:r for r in baseline}
    gains=[]
    for r in candidate:
        a,b=lookup[r['pair']]['reported_metrics'].get(key),r['reported_metrics'].get(key)
        if a is None or b is None or a<=0:
            return None,'missing-or-zero-resource-observation'
        a,b=Fraction(str(a)),Fraction(str(b))
        gains.append((a-b)*100/a)
    worst=min(gains)
    return (worst,'reported-resource-improvement') if worst>=p['min_improvement_percent'] else (None,'resource-threshold-not-met-in-every-pair')


def select(envelope, development):
    p=validate_plan(envelope)
    validate_groups(p,'development',development,p['variants'])
    base=p['baseline']
    results={}
    ranked=[]
    for key in sorted(set(p['variants'])-{base}):
        value,reason=score(p,development[base],development[key])
        results[key]={'eligible':value is not None,'reason':reason,'score':float(value) if value is not None else None}
        if value is not None: ranked.append((value,key))
    ranked.sort(reverse=True)
    winner=ranked[0][1] if ranked and (len(ranked)==1 or ranked[0][0]>ranked[1][0]) else None
    return {'schema':1,'kind':'optimization-selection','plan_sha256':envelope['sha256'],'status':'candidate-selected-for-holdout' if winner else 'retain-baseline','candidate':winner,'baseline':base,'objective':p['objective'],'development':results,'development_sha256':bm.sha(bm.canonical(development)), 'limitations':['No promotion from development evidence; ties retain baseline.','Resource metrics are operator-reported, not independently measured by this CLI.']}


def confirm(envelope, development, selection, holdout):
    p=validate_plan(envelope)
    actual=select(envelope,development)
    bm.require(actual==selection and actual['candidate'] is not None, 'selection mismatch or no development winner')
    base,winner=p['baseline'],actual['candidate']
    dev_ids=validate_groups(p,'development',development,p['variants'])
    hold_ids=validate_groups(p,'holdout',holdout,(base,winner))
    bm.require(not dev_ids & hold_ids, 'run IDs reused across splits')
    for key in (base,winner):
        bm.require({r['version'] for r in development[key]} == {r['version'] for r in holdout[key]}, 'variant version changed between splits')
    value,reason=score(p,holdout[base],holdout[winner])
    return {'schema':1,'kind':'optimization-confirmation','plan_sha256':envelope['sha256'],'status':'recommend-for-user-review' if value is not None else 'retain-baseline','candidate':winner,'baseline':base,'objective':p['objective'],'holdout_reason':reason,'holdout_score':float(value) if value is not None else None,'holdout_sha256':bm.sha(bm.canonical(holdout)),'limitations':['Reports and declared review are not tamper-proof; independent human/agent scope review is required.','A distinct harness hash does not prove semantic independence or absence of leakage.','No automatic adoption, memory promotion or workflow edits.']}


def main(argv=None):
    parser=argparse.ArgumentParser(description=__doc__)
    sub=parser.add_subparsers(dest='command',required=True)
    f=sub.add_parser('freeze'); f.add_argument('--manifest',required=True)
    s=sub.add_parser('select'); s.add_argument('--plan',required=True); s.add_argument('--development',required=True)
    c=sub.add_parser('confirm'); c.add_argument('--plan',required=True); c.add_argument('--development',required=True); c.add_argument('--selection',required=True); c.add_argument('--holdout',required=True)
    for item in (f,s,c): item.add_argument('--output')
    args=parser.parse_args(argv)
    try:
        if args.command=='freeze': result=freeze(args.manifest)
        elif args.command=='select': result=select(bm.load(args.plan),read_groups(args.development))
        else: result=confirm(bm.load(args.plan),read_groups(args.development),bm.load(args.selection),read_groups(args.holdout))
        bm.write_report(result,args.output)
        return 0
    except (OSError,ValueError,TypeError,KeyError,OverflowError,AttributeError):
        print('Optimization rejected: invalid plan, inputs, or mismatched evidence. Retain baseline.',file=sys.stderr)
        return 2


if __name__=='__main__':
    sys.exit(main())
