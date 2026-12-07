#!/usr/bin/env python3
"""Opt-in deterministic mode routing; no generation, execution or memory writes."""
import argparse
import sys
import benchmark as bm

MODES = ('Light', 'Full')
SIGNALS = {'narrow-edit', 'ordinary-project', 'complex-integration', 'cross-system',
           'high-impact', 'exhaustive-coverage', 'uncertain'}


def empirical(case, light, full):
    """Exact controlled case only. No extrapolation from unrelated histories."""
    control, checks = bm.case_spec(case)
    report = bm.compare(light, full)
    bm.require(report['control'] == control, 'benchmark controls do not match current case')
    bm.require(len(light) >= 3 and len(full) >= 3, 'need at least three matched pairs')
    expected = {c['id']: c['required'] for c in checks}
    for group, mode in ((light, 'Light'), (full, 'Full')):
        bm.require(all(r['mode'] == mode and r['unchanged'] for r in group), 'wrong mode or changed artifact')
        bm.require(all({c['id']: c['required'] for c in r['checks']} == expected for r in group), 'check identities differ from case')
        bm.require(all(c['status'] in ('pass', 'fail') for r in group for c in r['checks'] if c['required']), 'incomplete required evidence')
    def clean(group):
        return all(c['status'] == 'pass' for r in group for c in r['checks'] if c['required'])
    a, b = clean(light), clean(full)
    return ('Light' if a else 'Full') if a != b else None


def route(request, evidence=None):
    bm.fields(request, ('requested', 'signals'), ('preference',))
    requested = request['requested']
    preference = request.get('preference')
    signals = request['signals']
    bm.require(requested in (None, 'Auto', *MODES) and preference in (None, *MODES), 'invalid requested or preferred mode')
    bm.require(isinstance(signals, list) and all(isinstance(s, str) and s in SIGNALS for s in signals) and len(set(signals)) == len(signals), 'invalid task signals')
    if requested in MODES:
        mode, reason = requested, 'explicit-mode'
    elif requested is None:
        mode, reason = (preference, 'confirmed-preference') if preference else ('Full', 'legacy-default')
    elif 'exhaustive-coverage' in signals:
        mode, reason = 'Full', 'explicit-exhaustive-coverage'
    elif evidence in MODES:
        mode, reason = evidence, 'matched-outcome-evidence'
    elif preference:
        mode, reason = preference, 'confirmed-preference'
    elif set(signals) & {'complex-integration', 'cross-system', 'high-impact', 'uncertain'} or not signals:
        mode, reason = 'Full', 'conservative-task-routing'
    else:
        mode, reason = 'Light', 'pragmatic-task-routing'
    return {'schema': 1, 'kind': 'mode-decision', 'requested': requested, 'selection_mode': mode,
            'reason': reason, 'signals': signals, 'evidence_mode': evidence if requested == 'Auto' else None,
            'limitations': ['Task signals and preference are operator/agent declarations, not automatic semantic classification.', 'Benchmark reports are local and not tamper-proof; only the tested case is covered.', 'A routing decision does not guarantee downstream quality or change coverage gates.']}


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--input', required=True)
    parser.add_argument('--case')
    parser.add_argument('--light', nargs='+')
    parser.add_argument('--full', nargs='+')
    parser.add_argument('--output')
    args = parser.parse_args(argv)
    try:
        request = bm.load(args.input)
        # Explicit choices and legacy behavior never consult empirical evidence.
        result = route(request)
        if request['requested'] == 'Auto' and any((args.case, args.light, args.full)):
            bm.require(all((args.case, args.light, args.full)), 'provide case, light and full together')
            result = route(request, empirical(args.case, [bm.load(p) for p in args.light], [bm.load(p) for p in args.full]))
        bm.write_report(result, args.output)
        return 0
    except (OSError, ValueError, TypeError, KeyError, OverflowError):
        print('Routing rejected: invalid input or unmatched evidence. Use normal routing if unavailable.', file=sys.stderr)
        return 2


if __name__ == '__main__':
    sys.exit(main())
