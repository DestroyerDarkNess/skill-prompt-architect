import copy
import json
from pathlib import Path
import subprocess
import sys
import unittest

SCRIPTS=Path(__file__).resolve().parents[1]/'skills/skill-prompt-architect/scripts'
sys.path.insert(0,str(SCRIPTS))
from skill_gaps import assess


def ledger():
    return dict(schema=1,mode='Full',inventory_complete=True,installed=['python-pro'],gaps=[dict(id='db',importance='required',fallback='manual-review'),dict(id='docs',importance='optional',fallback='manual-docs')],candidates=[dict(repo='example-owner/example-repo',name='db-specialist',revision='a'*40,path='skills/db/SKILL.md',review='reviewed',covers=['db'],evidence=[dict(gap='db',line_start=5,line_end=9)],risks=[])])


class GapTests(unittest.TestCase):
    def test_reviewed_command_is_pinned_and_interactive(self):
        r=assess(ledger()); c=r['candidates'][0]; self.assertEqual(c['status'],'review_candidate'); self.assertEqual(c['install_argv'],['npx','skills','add','example-owner/example-repo@'+'a'*40,'--skill','db-specialist']); self.assertEqual(r['gaps_still_uninstalled'],['db','docs']); self.assertEqual(r['gaps_without_reviewed_candidate'],['docs'])
    def test_incomplete_inventory(self):
        l=ledger(); l['inventory_complete']=False; c=assess(l)['candidates'][0]; self.assertIn('inventory_incomplete',c['reasons']); self.assertIsNone(c['install_argv'])
    def test_name_collision(self):
        l=ledger(); l['candidates'][0]['name']='python-pro'; self.assertIsNone(assess(l)['candidates'][0]['install_argv'])
    def test_unreviewed(self):
        l=ledger(); l['candidates'][0]['review']='unreviewed'; self.assertIsNone(assess(l)['candidates'][0]['install_argv'])
    def test_missing_pin_or_path(self):
        for field in ('revision','path'):
            l=ledger(); l['candidates'][0][field]=None; self.assertIsNone(assess(l)['candidates'][0]['install_argv'])
    def test_missing_evidence(self):
        l=ledger(); l['candidates'][0]['covers'].append('docs'); self.assertIsNone(assess(l)['candidates'][0]['install_argv'])
    def test_unresolved_risk(self):
        l=ledger(); l['candidates'][0]['risks']=['unreviewed-script']; self.assertIsNone(assess(l)['candidates'][0]['install_argv'])
    def test_rank_required_first(self):
        l=ledger(); c=copy.deepcopy(l['candidates'][0]); c.update(name='doc-specialist',covers=['docs'],evidence=[dict(gap='docs',line_start=1,line_end=1)]); l['candidates'].insert(0,c); self.assertEqual(assess(l)['candidates'][0]['name'],'db-specialist')
    def test_reject_injection_and_traversal(self):
        for field,val in [('repo','-g/foo'),('repo','foo/bar;evil'),('name','*'),('revision','main'),('path','../SKILL.md'),('path','a/../../SKILL.md')]:
            l=ledger(); l['candidates'][0][field]=val; self.assertRaises(ValueError,assess,l)
    def test_unknown_gap_and_invalid_range(self):
        l=ledger(); l['candidates'][0]['covers']=['missing']; self.assertRaises(ValueError,assess,l)
        l=ledger(); l['candidates'][0]['evidence'][0]['line_end']=1; self.assertRaises(ValueError,assess,l)
    def test_no_candidates_fallback(self):
        l=ledger(); l['candidates']=[]; r=assess(l); self.assertEqual(r['gaps_without_reviewed_candidate'],['db','docs']); self.assertEqual(r['fallbacks']['db'],'manual-review')
    def test_mode_unchanged(self):
        l=ledger(); l['mode']='Light'; self.assertEqual(assess(l)['mode'],'Light')
    def test_ambiguous_source_name(self):
        l=ledger(); c=copy.deepcopy(l['candidates'][0]); c['path']='other/SKILL.md'; l['candidates'].append(c); self.assertTrue(all(r['install_argv'] is None for r in assess(l)['candidates']))
    def test_cli(self):
        p=subprocess.run([sys.executable,str(SCRIPTS/'skill_gaps.py'),'-'],input=json.dumps(ledger()),text=True,capture_output=True,timeout=10); self.assertEqual(p.returncode,0); self.assertEqual(json.loads(p.stdout)['candidates'][0]['status'],'review_candidate')
