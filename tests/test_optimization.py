"""Offline optimization regressions, including actual local benchmark capture."""
import copy
import json
from pathlib import Path
import sys
import tempfile
import unittest
from types import SimpleNamespace

SCRIPTS = Path(__file__).resolve().parents[1]/'skills/skill-prompt-architect/scripts'
sys.path.insert(0,str(SCRIPTS))
import optimize as opt
import benchmark as bm


class OptimizationTests(unittest.TestCase):
    def setUp(self):
        self.temp=tempfile.TemporaryDirectory(); self.addCleanup(self.temp.cleanup)
        self.root=Path(self.temp.name)
        for name in ('task','inventory','context','settings','original','candidate','other'):
            (self.root/(name+'.txt')).write_text(name)
        for split in ('development','holdout'):
            harness=self.root/(split+'.py')
            harness.write_text(f'# {split}\nfrom pathlib import Path\nassert Path("result.txt").read_text()=="good"\n')
            case=dict(case_id='case',agent='agent',model='model',environment='local',harness_files=[harness.name],checks=[dict(id=split,argv=[sys.executable,str(harness)],timeout_seconds=5,required=True)])
            case.update({n+'_file':n+'.txt' for n in ('task','inventory','context','settings')})
            (self.root/(split+'.json')).write_text(json.dumps(case))
        self.manifest=dict(mode='Light', baseline=dict(id='original',prompt_file='original.txt',reviewed=True),variants=[dict(id='candidate',prompt_file='candidate.txt',reviewed=True)],development_case='development.json',holdout_case='holdout.json',development_pairs=['d1','d2','d3'],holdout_pairs=['h1','h2','h3'],objective='required-correctness')
        self.freeze()

    def freeze(self):
        file=self.root/'manifest.json'; file.write_text(json.dumps(self.manifest)); self.envelope=opt.freeze(file); self.p=self.envelope['plan']

    def runs(self, split, variant, status):
        spec=self.p['splits'][split]
        return [dict(schema=1,kind='outcome-run',run_id=f'{variant}-{pair}',control=copy.deepcopy(spec['control']),variant=variant,version='4.0.0',mode=self.p['mode'],pair=pair,artifact=dict(sha256='a'*64,files=1,bytes=1),prompt_sha256=self.p['variants'][variant],prompt_bytes=10,unchanged=True,checks=[dict(id=cid,required=required,status=status,exit_code=0 if status=='pass' else 1,seconds=0.01,stdout_sha256='b'*64,stderr_sha256='c'*64) for cid,required in spec['checks'].items()],human_review={},reported_metrics={}) for pair in spec['pairs']]

    def groups(self, split='development', a='fail', b='pass'):
        return {'original':self.runs(split,'original',a),'candidate':self.runs(split,'candidate',b)}

    def test_selection_confirmation(self):
        dev=self.groups(); selection=opt.select(self.envelope,dev)
        self.assertEqual(selection['candidate'],'candidate')
        self.assertEqual(opt.confirm(self.envelope,dev,selection,self.groups('holdout'))['status'],'recommend-for-user-review')

    def test_holdout_failure(self):
        dev=self.groups(); selection=opt.select(self.envelope,dev)
        self.assertEqual(opt.confirm(self.envelope,dev,selection,self.groups('holdout','pass','fail'))['status'],'retain-baseline')

    def test_no_improvement(self):
        self.assertEqual(opt.select(self.envelope,self.groups(a='pass'))['status'],'retain-baseline')

    def test_missing_pair(self):
        dev=self.groups(); dev['candidate'].pop()
        with self.assertRaises(bm.Invalid): opt.select(self.envelope,dev)

    def test_mode_drift(self):
        dev=self.groups(); dev['candidate'][0]['mode']='Full'
        with self.assertRaises(bm.Invalid): opt.select(self.envelope,dev)

    def test_prompt_drift(self):
        dev=self.groups(); dev['candidate'][0]['prompt_sha256']='0'*64
        with self.assertRaises(bm.Invalid): opt.select(self.envelope,dev)

    def test_control_drift(self):
        dev=self.groups(); dev['candidate'][0]['control']['model']='other'
        with self.assertRaises(bm.Invalid): opt.select(self.envelope,dev)

    def test_unobserved(self):
        dev=self.groups(); dev['candidate'][0]['checks'][0].update(status='not-run',exit_code=None,seconds=None,stdout_sha256=None,stderr_sha256=None)
        self.assertEqual(opt.select(self.envelope,dev)['status'],'retain-baseline')

    def test_mutated(self):
        dev=self.groups(); dev['candidate'][0]['unchanged']=False
        self.assertEqual(opt.select(self.envelope,dev)['status'],'retain-baseline')

    def test_tampered_plan(self):
        self.p['objective']='input_tokens'
        with self.assertRaises(bm.Invalid): opt.select(self.envelope,self.groups())

    def test_tampered_selection(self):
        dev=self.groups(); selection=opt.select(self.envelope,dev); selection['development_sha256']='0'*64
        with self.assertRaises(bm.Invalid): opt.confirm(self.envelope,dev,selection,self.groups('holdout'))

    def test_reused_run_id(self):
        dev=self.groups(); selection=opt.select(self.envelope,dev); hold=self.groups('holdout'); hold['original'][0]['run_id']=dev['original'][0]['run_id']
        with self.assertRaises(bm.Invalid): opt.confirm(self.envelope,dev,selection,hold)

    def test_version_drift_between_splits(self):
        dev=self.groups(); selection=opt.select(self.envelope,dev); hold=self.groups('holdout')
        for r in hold['candidate']: r['version']='4.0.1'
        with self.assertRaises(bm.Invalid): opt.confirm(self.envelope,dev,selection,hold)

    def test_duplicate_harness(self):
        self.manifest['holdout_case']='development.json'
        with self.assertRaises(bm.Invalid): self.freeze()

    def test_overlapping_pairs(self):
        self.manifest['holdout_pairs']=['d1','h2','h3']
        with self.assertRaises(bm.Invalid): self.freeze()

    def test_unreviewed(self):
        self.manifest['variants'][0]['reviewed']=False
        with self.assertRaises(bm.Invalid): self.freeze()

    def test_duplicate_prompt(self):
        self.manifest['variants'][0]['prompt_file']='original.txt'
        with self.assertRaises(bm.Invalid): self.freeze()

    def test_tie_retains_baseline(self):
        self.manifest['variants'].append(dict(id='other',prompt_file='other.txt',reviewed=True)); self.freeze()
        dev=self.groups(); dev['other']=self.runs('development','other','pass')
        self.assertEqual(opt.select(self.envelope,dev)['status'],'retain-baseline')

    def test_resource_objective(self):
        self.manifest.update(objective='input_tokens',min_improvement_percent=20); self.freeze(); dev=self.groups(a='pass')
        for r in dev['original']: r['reported_metrics']['input_tokens']=100
        for r in dev['candidate']: r['reported_metrics']['input_tokens']=70
        self.assertEqual(opt.select(self.envelope,dev)['candidate'],'candidate')
        dev['candidate'][0]['reported_metrics']['input_tokens']=90
        self.assertIsNone(opt.select(self.envelope,dev)['candidate'])

    def test_resource_missing(self):
        self.manifest['objective']='cost_usd'; self.freeze()
        self.assertIsNone(opt.select(self.envelope,self.groups(a='pass'))['candidate'])

    def test_actual_benchmark_captures(self):
        groups={}
        for split in ('development','holdout'):
            groups[split]={}
            for variant,artifact in [('original','bad'),('candidate','good')]:
                reports=[]
                for pair in self.p['splits'][split]['pairs']:
                    workspace=self.root/f'{variant}-{pair}'; workspace.mkdir(); (workspace/'result.txt').write_text(artifact)
                    args=SimpleNamespace(case=self.root/(split+'.json'),workspace=workspace,prompt=self.root/(variant+'.txt'),artifact=['result.txt'],variant=variant,pair=pair,version='4.0.0',mode='Light',output=None,review=None,metrics=None,execute_trusted_checks=True)
                    reports.append(bm.capture(args))
                groups[split][variant]=reports
        sel=opt.select(self.envelope,groups['development'])
        self.assertEqual(opt.confirm(self.envelope,groups['development'],sel,groups['holdout'])['status'],'recommend-for-user-review')

if __name__=='__main__': unittest.main()
