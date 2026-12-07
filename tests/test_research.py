"""Research planning and evidence registry: synthetic attestations, no network."""
import copy
import datetime as dt
import json
import subprocess
import sys
import unittest
from pathlib import Path

SCRIPTS = Path(__file__).resolve().parents[1] / 'skills/skill-prompt-architect/scripts'
sys.path.insert(0, str(SCRIPTS))
import research as r

TODAY = dt.date(2026, 12, 7)


def question(qid='Q1', required=True, priority=5):
    return dict(id=qid, question='Which behavior satisfies the requirement?', priority=priority,
                required=required, min_origins=1, primary_required=True, max_age_days=90)


def source(sid='S1', origin='original', **overrides):
    return dict(dict(id=sid, kind='official', origin=origin, locator='document:'+sid,
                     title='Synthetic fixture', access='inspected', observed_on='2026-12-07',
                     published_on=None, revision='fixture-v1'), **overrides)


def ev(sid='S1', stance='supports'):
    return dict(source_id=sid, anchor='section 1', stance=stance, paraphrase='Synthetic observation.')


def claim(cid='C1', qid='Q1'):
    return dict(id=cid, question_id=qid, statement='A bounded synthetic statement.', material=True, evidence=[ev()])


def ledger():
    p = dict(schema=1, scope='fixture', domain='technical', budget=dict(max_questions=4, max_sources=8), questions=[question()])
    return dict(schema=1, plan=p, plan_sha256=r.digest(p), sources=[source()], claims=[claim()], decisions=[])


def decision():
    return dict(id='D1', question_ids=['Q1'], requirement_ids=['R1'], selected='A1', rationale='Bounded rationale.', risks=['A risk.'], validation='Acceptance test.', alternatives=[
        dict(id='A1', label='First option', disposition='viable', rationale='Fits.', claim_ids=['C1']),
        dict(id='A2', label='Second option', disposition='rejected', rationale='Does not fit.', claim_ids=['C2'])])


def audit(x):
    x['plan_sha256'] = r.digest(x['plan'])
    return r.audit(x, TODAY)


class ResearchTests(unittest.TestCase):
    def test_supported_not_truth(self):
        result = audit(ledger())
        self.assertEqual(result['status'], 'review_ready_attestation')
        self.assertIn('not source authenticity', result['note'])

    def test_required_before_optional(self):
        p = ledger()['plan']; p['questions'] += [question('Q2', False, 5), question('Q3', True, 1)]
        p['budget']['max_questions'] = 2
        self.assertEqual(r.plan_research(p)['scheduled'], ['Q1', 'Q3'])

    def test_required_deferred_blocks(self):
        x = ledger(); x['plan']['questions'].append(question('Q2')); x['plan']['budget']['max_questions'] = 1
        self.assertEqual(r.plan_research(x['plan'])['status'], 'budget_blocked')
        self.assertEqual(audit(x)['status'], 'blocked')

    def test_impossible_origin_quota(self):
        p = ledger()['plan']; p['questions'][0]['min_origins'] = 3; p['budget']['max_sources'] = 2
        self.assertEqual(r.plan_research(p)['blockers'], ['Q1'])

    def test_optional_deferred_partial(self):
        x = ledger(); x['plan']['questions'].append(question('Q2', False)); x['plan']['budget']['max_questions'] = 1
        self.assertEqual(audit(x)['status'], 'partial')

    def test_no_material_claim_blocks(self):
        x = ledger(); x['claims'][0]['material'] = False
        self.assertEqual(audit(x)['status'], 'blocked')

    def test_independent_origins(self):
        x = ledger(); x['plan']['questions'][0]['min_origins'] = 2; x['sources'].append(source('S2')); x['claims'][0]['evidence'].append(ev('S2'))
        self.assertEqual(audit(x)['claims'][0]['status'], 'insufficient')
        x['sources'][1]['origin'] = 'independent'
        self.assertEqual(audit(x)['claims'][0]['status'], 'supported_attestation')

    def test_secondary_only(self):
        x = ledger(); x['sources'][0]['kind'] = 'secondary'
        self.assertEqual(audit(x)['status'], 'blocked')
        x['plan']['questions'][0]['primary_required'] = False
        self.assertEqual(audit(x)['status'], 'review_ready_attestation')

    def test_uninspected_source(self):
        x = ledger(); x['sources'][0].update(access='unavailable', observed_on=None, revision=None)
        self.assertEqual(audit(x)['claims'][0]['ignored'][0]['reason'], 'not_inspected')
        self.assertEqual(audit(x)['status'], 'blocked')

    def test_stale_support(self):
        x = ledger(); x['sources'][0]['observed_on'] = '2025-01-01'
        self.assertEqual(audit(x)['claims'][0]['status'], 'insufficient')

    def test_conflict_even_same_origin(self):
        x = ledger(); x['claims'][0]['evidence'].append(ev(stance='contradicts'))
        self.assertEqual(audit(x)['claims'][0]['status'], 'contested')
        self.assertEqual(audit(x)['status'], 'blocked')

    def test_contradiction_only(self):
        x = ledger(); x['claims'][0]['evidence'][0]['stance'] = 'contradicts'
        self.assertEqual(audit(x)['claims'][0]['status'], 'contradicted')

    def test_stale_contradiction_not_silently_dropped(self):
        x = ledger(); x['sources'].append(source('S2', observed_on='2025-01-01')); x['claims'][0]['evidence'].append(ev('S2', 'contradicts'))
        self.assertEqual(audit(x)['claims'][0]['status'], 'needs_revalidation')

    def test_context_not_support(self):
        x = ledger(); x['claims'][0]['evidence'][0]['stance'] = 'context'
        self.assertEqual(audit(x)['status'], 'blocked')

    def test_decision_ready(self):
        x = ledger(); x['claims'].append(claim('C2')); x['decisions'] = [decision()]
        self.assertEqual(audit(x)['decisions'][0]['status'], 'review_ready_attestation')

    def test_unknown_alternative_blocks_selection(self):
        x = ledger(); x['claims'].append(claim('C2')); x['decisions'] = [decision()]; x['decisions'][0]['alternatives'][1]['disposition'] = 'unknown'
        self.assertEqual(audit(x)['status'], 'blocked')

    def test_unresolved_optional_link_blocks_decision(self):
        x = ledger(); x['claims'].append(claim('C2')); x['decisions'] = [decision()]; x['plan']['questions'].append(question('Q2', False)); x['decisions'][0]['question_ids'].append('Q2')
        self.assertEqual(audit(x)['status'], 'blocked')

    def test_deferred_decision_partial(self):
        x = ledger(); x['claims'].append(claim('C2')); x['decisions'] = [decision()]; x['decisions'][0]['selected'] = None
        self.assertEqual(audit(x)['status'], 'partial')

    def test_dangling_evidence(self):
        x = ledger(); x['claims'][0]['evidence'][0]['source_id'] = 'missing'
        with self.assertRaises(ValueError): audit(x)

    def test_cross_question_decision_link(self):
        x = ledger(); x['plan']['questions'].append(question('Q2')); x['claims'].append(claim('C2', 'Q2')); x['decisions'] = [decision()]
        with self.assertRaises(ValueError): audit(x)

    def test_plan_hash_mismatch(self):
        x = ledger(); x['plan']['questions'][0]['priority'] = 2
        with self.assertRaises(ValueError): r.audit(x, TODAY)

    def test_date_chronology(self):
        for observed, published in [('2026-12-08', None), ('2026-12-01','2026-12-02')]:
            with self.subTest(observed=observed, published=published):
                x = ledger(); x['sources'][0].update(observed_on=observed, published_on=published)
                with self.assertRaises(ValueError): audit(x)

    def test_private_locator_forms_rejected(self):
        for loc in ['file:///private/a', 'https://user:pw@example.com/', 'https://example.com/?token=x', '/home/a']:
            with self.subTest(loc=loc):
                x = ledger(); x['sources'][0]['locator'] = loc
                with self.assertRaises(ValueError): audit(x)

    def test_duplicate_sources_and_budget(self):
        x = ledger(); x['sources'].append(source('S2', locator='document:S1'))
        with self.assertRaises(ValueError): audit(x)
        x['sources'][1]['locator'] = 'document:S2'; x['plan']['budget']['max_sources'] = 1
        with self.assertRaises(ValueError): audit(x)

    def test_cli_no_text_leak_and_status(self):
        x = ledger(); x['claims'][0]['evidence'] = []
        proc = subprocess.run([sys.executable, str(SCRIPTS/'research.py'), 'audit', '-'], input=json.dumps(x), text=True, capture_output=True, timeout=10)
        self.assertEqual(proc.returncode, 2)
        self.assertEqual(json.loads(proc.stdout)['status'], 'blocked')
        self.assertNotIn(x['claims'][0]['statement'], proc.stdout)

    def test_cli_duplicate_json(self):
        proc = subprocess.run([sys.executable, str(SCRIPTS/'research.py'), 'plan', '-'], input='{"schema":1,"schema":1}', text=True, capture_output=True, timeout=10)
        self.assertEqual(proc.returncode, 1)

    def test_schema_bool_rejected(self):
        x = ledger(); x['schema'] = True
        with self.assertRaises(ValueError): audit(x)


if __name__ == '__main__':
    unittest.main()
