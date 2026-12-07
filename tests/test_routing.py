"""Auto is the default dispatcher and never changes explicit engine choices."""
import copy
from pathlib import Path
import sys
import unittest
from unittest.mock import patch
SCRIPTS=Path(__file__).resolve().parents[1]/'skills/skill-prompt-architect/scripts'
sys.path.insert(0,str(SCRIPTS))
import routing
import benchmark as bm

class RoutingTests(unittest.TestCase):
    def mode(self, requested=None, signals=None, preference=None, evidence=None):
        return routing.route(dict(requested=requested,signals=signals or [],preference=preference),evidence)['selection_mode']
    def test_default_auto_narrow(self): self.assertEqual(self.mode(signals=['narrow-edit']),'Light')
    def test_explicit_light(self): self.assertEqual(self.mode('Light',['exhaustive-coverage'],'Full','Full'),'Light')
    def test_explicit_full(self): self.assertEqual(self.mode('Full',['narrow-edit'],'Light','Light'),'Full')
    def test_default_auto_preference(self): self.assertEqual(self.mode(preference='Light'),'Light')
    def test_default_auto_matched_evidence(self): self.assertEqual(self.mode(preference='Light',evidence='Full'),'Full')
    def test_default_auto_complex(self): self.assertEqual(self.mode(signals=['cross-system']),'Full')
    def test_default_auto_metadata(self): self.assertEqual(routing.route(dict(requested=None,signals=['ordinary-project']))['effective_request'],'Auto')
    def test_auto_normal(self): self.assertEqual(self.mode('Auto',['ordinary-project']),'Light')
    def test_auto_complex(self): self.assertEqual(self.mode('Auto',['complex-integration']),'Full')
    def test_auto_uncertain(self): self.assertEqual(self.mode('Auto'),'Full')
    def test_auto_preference(self): self.assertEqual(self.mode('Auto',['ordinary-project'],'Full'),'Full')
    def test_auto_evidence(self): self.assertEqual(self.mode('Auto',['ordinary-project'],'Light','Full'),'Full')
    def test_auto_exhaustive(self): self.assertEqual(self.mode('Auto',['exhaustive-coverage'],'Light','Light'),'Full')
    def test_invalid_preference(self):
        with self.assertRaises(bm.Invalid): self.mode('Auto',preference='Auto')
    def test_unknown_signal(self):
        with self.assertRaises(bm.Invalid): self.mode('Auto',['unknown'])
    def test_evidence_controls(self):
        with patch.object(bm,'case_spec',return_value=({'case':'a'},[])), patch.object(bm,'compare',return_value={'control':{'case':'b'}}):
            with self.assertRaises(bm.Invalid): routing.empirical('case',[],[])
    def test_empirical_requires_repetition(self):
        with patch.object(bm,'case_spec',return_value=({'case':'a'},[])), patch.object(bm,'compare',return_value={'control':{'case':'a'}}):
            with self.assertRaises(bm.Invalid): routing.empirical('case',[],[])
    def test_empirical_winner_and_incomplete(self):
        checks=[{'id':'test','required':True}]
        light=[{'mode':'Light','unchanged':True,'checks':[dict(checks[0],status='pass')]} for _ in range(3)]
        full=[{'mode':'Full','unchanged':True,'checks':[dict(checks[0],status='fail')]} for _ in range(3)]
        with patch.object(bm,'case_spec',return_value=({'case':'a'},checks)), patch.object(bm,'compare',return_value={'control':{'case':'a'}}):
            self.assertEqual(routing.empirical('case',light,full),'Light')
            for r in full: r['checks'][0]['status']='pass'
            self.assertIsNone(routing.empirical('case',light,full))
            full[0]['checks'][0]['status']='timeout'
            with self.assertRaises(bm.Invalid): routing.empirical('case',light,full)

if __name__=='__main__': unittest.main()
