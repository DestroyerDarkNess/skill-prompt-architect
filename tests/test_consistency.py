"""Deterministic declared-ledger regressions, not LLM evaluation."""
import copy
import datetime as dt
import json
from pathlib import Path
import subprocess
import sys
import unittest

SCRIPTS = Path(__file__).resolve().parents[1] / 'skills/skill-prompt-architect/scripts'
sys.path.insert(0, str(SCRIPTS))
import consistency as c

TODAY = dt.date(2026, 12, 7)


def ledger():
    r = {'id': 'R1', 'anchor': 'user.L1', 'key': 'countries.minimum', 'op': 'ge', 'value': 195}
    return {'schema': 1, 'requirements': [r],
            'directives': [dict(r, id='D1', anchor='prompt.L1', origin='required', links=['R1'])],
            'acceptance': [dict(r, id='A1', anchor='prompt.L2', links=['R1'])], 'facts': [],
            'review': {k: {'status': 'pass', 'anchor': 'review.'+k} for k in c.CATEGORIES}}


def codes(data):
    return {x['code'] for x in c.audit(data, TODAY)['findings']}


class ConsistencyTests(unittest.TestCase):
    def test_valid_ledger(self):
        self.assertEqual(c.audit(ledger(), TODAY)['status'], 'declared_checks_pass')

    def test_weak_acceptance(self):
        x = ledger(); x['acceptance'][0]['value'] = 190
        self.assertIn('weak_acceptance', codes(x))
        self.assertEqual(c.audit(x, TODAY)['status'], 'fail')

    def test_stronger_acceptance(self):
        x = ledger(); x['acceptance'][0]['value'] = 200
        self.assertFalse(codes(x))

    def test_incompatible_thresholds(self):
        x = ledger(); x['directives'][0].update(op='le', value=190)
        self.assertIn('contradictory_constraints', codes(x))

    def test_conflicting_tool_choices(self):
        x = ledger()
        for ident, value in [('D2', 'ruff'), ('D3', 'black')]:
            x['directives'].append(dict(id=ident, anchor='prompt.'+ident, key='formatter.primary', op='eq', value=value, origin='necessary', links=['R1']))
        self.assertIn('contradictory_constraints', codes(x))

    def test_scope_creep_and_optional(self):
        x = ledger(); x['directives'].append(dict(id='D2', anchor='prompt.L8', key='cache.enabled', op='eq', value=True, origin='necessary', links=[]))
        self.assertIn('untraced_active_directive', codes(x))
        x['directives'][-1]['origin'] = 'optional'
        self.assertFalse(codes(x))

    def test_missing_coverage(self):
        x = ledger(); x['directives'].clear(); x['acceptance'].clear()
        self.assertTrue({'missing_directive_coverage', 'missing_acceptance_coverage'} <= codes(x))

    def test_different_unit_keys_do_not_imply(self):
        x = ledger(); x['acceptance'][0]['key'] = 'coverage.percent'
        self.assertIn('missing_acceptance_coverage', codes(x))

    def test_boolean_and_number_distinct(self):
        self.assertFalse(c.compatible(('x','eq',True), ('x','eq',1)))

    def test_stale_and_deprecated(self):
        x = ledger(); x['facts'] = [{'id':'F1','anchor':'prompt.L8','status':'observed','checked_on':'2026-01-01','expires_on':'2026-02-01','evidence_ref':'E1'}, {'id':'F2','anchor':'prompt.L9','status':'deprecated'}]
        self.assertTrue({'stale_fact','deprecated_fact'} <= codes(x))

    def test_unknown_claim_review_required(self):
        x = ledger(); x['facts'] = [{'id':'F1','anchor':'prompt.L8','status':'unverified'}]
        self.assertEqual(c.audit(x,TODAY)['status'],'review_required')

    def test_manual_semantic_failure(self):
        x = ledger(); x['review']['semantics']['status'] = 'fail'
        self.assertIn('semantic_review_fail', codes(x))

    def test_missing_review_never_passes(self):
        x = ledger(); del x['review']['security']
        self.assertEqual(c.audit(x,TODAY)['status'],'review_required')

    def test_invalid_metadata(self):
        for mutation in ('duplicate', 'unknown_link', 'future', 'nan', 'bad_origin'):
            with self.subTest(mutation=mutation):
                x = ledger()
                if mutation == 'duplicate': x['acceptance'][0]['id'] = 'D1'
                elif mutation == 'unknown_link': x['acceptance'][0]['links'] = ['MISSING']
                elif mutation == 'future': x['facts'] = [dict(id='F1',anchor='p',status='observed',checked_on='2027-01-01',expires_on='2027-02-01',evidence_ref='E')]
                elif mutation == 'nan': x['requirements'][0]['value'] = float('nan')
                else: x['directives'][0]['origin'] = 'invented'
                with self.assertRaises(ValueError): c.audit(x, TODAY)

    def test_cli_exit_codes(self):
        for expected in (0,1,2,3):
            x = ledger()
            if expected == 1: x['acceptance'][0]['value'] = 190
            elif expected == 2: x['schema'] = 5
            elif expected == 3: x['review']['semantics']['status'] = 'uncertain'
            out = subprocess.run([sys.executable,str(SCRIPTS/'consistency.py'),'-'], input=json.dumps(x), text=True, capture_output=True)
            self.assertEqual(out.returncode,expected,out.stderr)

    def test_cli_rejects_duplicate_json_key(self):
        out = subprocess.run([sys.executable,str(SCRIPTS/'consistency.py'),'-'],input='{"schema":1,"schema":1}',text=True,capture_output=True)
        self.assertEqual(out.returncode,2)
