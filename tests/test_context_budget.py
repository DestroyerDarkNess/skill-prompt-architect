import copy
import json
from pathlib import Path
import subprocess
import sys
import unittest

SCRIPTS = Path(__file__).resolve().parents[1] / 'skills/skill-prompt-architect/scripts'
sys.path.insert(0, str(SCRIPTS))
from context_budget import plan


def block(ident, n, kind='optional', priority=50, deps=()):
    return dict(id=ident,tokens=n,kind=kind,priority=priority,depends_on=list(deps))


def ledger():
    return dict(schema=1,mode='Light',window=100,reserved=dict(host=20,output=20,margin=10),count_method='estimate',blocks=[block('req',20,'protected'),block('test',10,'protected',deps=['req']),block('example',25),block('extra',10)])


class BudgetTests(unittest.TestCase):
    def test_protected_and_optional(self):
        r=plan(ledger()); self.assertEqual(r['keep'],['req','test','extra']); self.assertEqual(r['optional_omit_candidates'],['example']); self.assertEqual(r['remaining'],10)
    def test_mode_invariant(self):
        for mode in ('Light','Full'):
            l=ledger(); l['mode']=mode; self.assertEqual(plan(l)['mode'],mode)
    def test_overflow_retains_every_protected_block(self):
        l=ledger(); l['window']=70; r=plan(l); self.assertEqual(r['status'],'protected_over_budget'); self.assertEqual(r['keep'],['req','test']); self.assertEqual(r['remaining'],-10)
    def test_transitive_dependency(self):
        l=ledger(); l['blocks']=[block('req',10,'protected',deps=['b']),block('b',15,deps=['c']),block('c',10)]; r=plan(l); self.assertEqual(r['protected_tokens'],35); self.assertEqual(r['keep'],['req','b','c'])
    def test_optional_group_atomic(self):
        l=ledger(); l['blocks']=[block('req',30,'protected'),block('large',15,priority=100,deps=['base']),block('base',10,priority=0),block('small',10,priority=50)]; self.assertEqual(plan(l)['keep'],['req','base','small'])
    def test_priority_deterministic(self):
        l=ledger(); l['blocks']=[block('req',30,'protected'),block('low',20,priority=1),block('high',20,priority=99)]; self.assertEqual(plan(l)['keep'],['req','high'])
    def test_estimate_never_verified(self):
        r=plan(ledger()); self.assertEqual(r['count_method'],'estimate'); self.assertTrue(r['requires_final_recount'])
    def test_actual_block_counts_still_need_recount(self):
        l=ledger(); l['count_method']='target_tokenizer'; self.assertTrue(plan(l)['requires_final_recount'])
    def test_cycle_even_optional_rejected(self):
        l=ledger(); l['blocks'][2]['depends_on']=['extra']; l['blocks'][3]['depends_on']=['example']; self.assertRaises(ValueError,plan,l)
    def test_unknown_dependency(self):
        l=ledger(); l['blocks'][2]['depends_on']=['absent']; self.assertRaises(ValueError,plan,l)
    def test_invalid_counts_and_duplicate_ids(self):
        for n in (True,-1,0,1.5):
            l=ledger(); l['blocks'][0]['tokens']=n; self.assertRaises(ValueError,plan,l)
        l=ledger(); l['blocks'].append(copy.deepcopy(l['blocks'][0])); self.assertRaises(ValueError,plan,l)
    def test_no_protected_or_missing_reserve(self):
        l=ledger(); l['blocks']=[block('a',10)]; self.assertRaises(ValueError,plan,l)
        l=ledger(); l['reserved']['output']=0; self.assertRaises(ValueError,plan,l)
    def test_cli(self):
        l=ledger(); l['window']=70; p=subprocess.run([sys.executable,str(SCRIPTS/'context_budget.py'),'-'],input=json.dumps(l),text=True,capture_output=True,timeout=10); self.assertEqual(p.returncode,1); self.assertEqual(json.loads(p.stdout)['status'],'protected_over_budget')
