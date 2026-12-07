"""Behavior runner tests use a synthetic subprocess adapter, never a live LLM."""
import importlib.util
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

SCRIPTS=Path(__file__).resolve().parents[1]/'skills/skill-prompt-architect/scripts'
sys.path.insert(0,str(SCRIPTS))
import behavior as h
import benchmark as b

ADAPTER='''import json, os
from pathlib import Path
root=Path(os.environ['SPA_WORKSPACE'])
assert (root/'seed.txt').read_text()=='fixture'
assert not (root/'prompt.md').exists()
skill=Path(os.environ['SPA_SKILL_DIR'])
version=(skill/'SKILL.md').read_text()
Path(os.environ['SPA_PROMPT_FILE']).write_text('master prompt')
(root/'result.txt').write_text('ok')
Path(os.environ['SPA_METRICS_FILE']).write_text(json.dumps({'input_tokens': 100 if '1.0' in version else 80}))
Path(os.environ['SPA_TRACE_FILE']).write_text(json.dumps({'resolved_mode':os.environ['SPA_MODE'],'loaded_files':['SKILL.md']}))
(root/'seed.txt').write_text('changed in this trial only')
'''


class BehaviorTests(unittest.TestCase):
    def setUp(self):
        self.temp=tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root=Path(self.temp.name)
        for folder,version in [('old','1.0'),('new','2.0')]:
            p=self.root/folder;p.mkdir()
            (p/'SKILL.md').write_text(f"---\nname: skill-prompt-architect\nmetadata:\n  version: '{version}'\n---\n",encoding='utf-8')
        (self.root/'fixture').mkdir();(self.root/'fixture/seed.txt').write_text('fixture')
        for name in ['task','inventory','context','settings']:
            (self.root/(name+'.txt')).write_text(name)
        harness=self.root/'accept.py';harness.write_text("from pathlib import Path\nassert Path('result.txt').read_text()=='ok'\n")
        self.case={'case_id':'H01','task_file':'task.txt','inventory_file':'inventory.txt','context_file':'context.txt','settings_file':'settings.txt','agent':'fake','model':'model-alias','environment':'test','harness_files':['accept.py'],'checks':[{'id':'correct','argv':[sys.executable,str(harness)],'timeout_seconds':5,'required':True}]}
        self.write('case.json',self.case)
        (self.root/'adapter.py').write_text(ADAPTER)
        self.spec={'schema':1,'experiment_id':'experiment','baseline':{'version':'1.0','skill_dir':'old'},'candidate':{'version':'2.0','skill_dir':'new'},'adapter':{'script':'adapter.py','kind':'synthetic','timeout_seconds':5,'support_files':[]},'skill_path':'.opencode/skills/skill-prompt-architect','repetitions':3,'cases':[{'case':'case.json','mode':'Light','fixture':'fixture','prompt':'prompt.md','artifacts':['result.txt']}]}
        self.write('manifest.json',self.spec)
        self.manifest=self.root/'manifest.json';self.dest=self.root/'run'

    def write(self,name,obj): (self.root/name).write_text(json.dumps(obj),encoding='utf-8')
    def plan(self): return h.read_spec(self.manifest)[1]
    def execute(self): return h.run(self.manifest,self.plan(),self.dest)
    def mutate_adapter(self,code): (self.root/'adapter.py').write_text(ADAPTER+'\n'+code)
    def reject(self):
        self.write('manifest.json',self.spec)
        with self.assertRaises(b.Invalid): self.plan()

    def test_counterbalanced_schedule(self):
        p=self.plan();self.assertEqual([x['side'] for x in p['slots']],['baseline','candidate','candidate','baseline','baseline','candidate'])
        self.assertEqual(p,h.validate_plan(p));self.assertEqual(p,self.plan())
    def test_six_actual_trials_and_checks(self):
        r=self.execute();self.assertEqual(r['status'],'no-required-regression-observed');self.assertEqual(r['recorded_attempts'],6)
        c=r['cases'][0];self.assertEqual(c['captured_pairs'],3);self.assertEqual(c['paired_metric_deltas']['input_tokens'],{'pairs':3,'median':-20})
        self.assertEqual(c['paired_metric_deltas']['cost_usd'],{'pairs':0,'median':None})
        self.assertEqual(c['attempts'][0]['trace']['baseline']['resolved_mode'],'Light')
        self.assertEqual((self.root/'fixture/seed.txt').read_text(),'fixture')
        self.assertEqual(h.audit(self.dest),r)
    def test_real_required_regression(self):
        self.mutate_adapter("if '2.0' in version: (root/'result.txt').write_text('broken')")
        r=self.execute();self.assertEqual(r['status'],'regression');self.assertEqual(r['cases'][0]['captured_pairs'],3)
    def test_host_failure_not_dropped(self):
        self.mutate_adapter("if '2.0' in version: raise SystemExit(9)")
        r=self.execute();self.assertEqual(r['status'],'inconclusive');self.assertEqual(r['recorded_attempts'],6)
        self.assertEqual(r['cases'][0]['attempts'][0]['candidate'],'host-fail')
    def test_missing_artifacts(self):
        self.mutate_adapter("if '2.0' in version: (root/'result.txt').unlink()")
        r=self.execute();self.assertEqual(r['cases'][0]['attempts'][0]['candidate'],'invalid-artifacts')
    def test_mode_mismatch(self):
        self.mutate_adapter("if '2.0' in version: Path(os.environ['SPA_TRACE_FILE']).write_text(json.dumps({'resolved_mode':'Full'}))")
        r=self.execute();self.assertEqual(r['cases'][0]['attempts'][0]['candidate'],'mode-mismatch');self.assertEqual(r['status'],'inconclusive')
    def test_staged_skill_change_stops(self):
        self.mutate_adapter("(skill/'SKILL.md').write_text('changed')")
        r=self.execute();self.assertEqual(r['recorded_attempts'],1);self.assertEqual(r['status'],'inconclusive')
    def test_control_change_stops(self):
        self.mutate_adapter("Path(os.environ['SPA_TASK_FILE']).write_text('changed')")
        r=self.execute();self.assertEqual(r['recorded_attempts'],1);self.assertEqual(r['cases'][0]['attempts'][0]['baseline'],'control-drift')
    def test_preapproved_plan_detects_source_changes(self):
        plan=self.plan();(self.root/'adapter.py').write_text('pass')
        with self.assertRaises(b.Invalid): h.run(self.manifest,plan,self.dest)
        self.assertFalse(self.dest.exists())
    def test_reject_wrong_version(self):
        self.spec['baseline']['version']='wrong';self.reject()
    def test_reject_too_few_pairs(self):
        self.spec['repetitions']=2;self.reject()
    def test_reject_same_release(self):
        self.spec['candidate']=self.spec['baseline'];self.reject()
    def test_reject_unsafe_paths(self):
        for name in ('../outside','C:\\outside','.'):
            self.spec['cases'][0]['prompt']=name;self.reject()
    def test_reject_skill_artifact(self):
        self.spec['cases'][0]['artifacts']=['.opencode'];self.reject()
    def test_reject_fixture_with_prompt(self):
        (self.root/'fixture/prompt.md').write_text('preexisting');self.reject()
    def test_reject_duplicate_json(self):
        self.manifest.write_text('{"schema":1,"schema":1}')
        with self.assertRaises(b.Invalid): self.plan()
    def test_missing_record_blocks_success(self):
        self.execute();(self.dest/'slot-002.json').unlink()
        r=h.audit(self.dest);self.assertEqual(r['status'],'inconclusive');self.assertEqual(r['recorded_attempts'],5)
    def test_tampered_slot_rejected(self):
        self.execute();p=self.dest/'slot-001.json';data=h.load(p);data['outcome']['pair']='other';p.write_text(json.dumps(data))
        with self.assertRaises(b.Invalid): h.audit(self.dest)
    def test_tampered_plan_rejected(self):
        p=self.plan();p['slots'].pop()
        with self.assertRaises(b.Invalid): h.validate_plan(p)
    def test_timeout(self):
        self.spec['adapter']['timeout_seconds']=1;self.write('manifest.json',self.spec)
        # One invocation suffices to test actual termination, without six slow sleeps.
        p=self.root/'slow.py';p.write_text('import time;time.sleep(10)')
        result=h.invoke_adapter(p,self.root,{},1);self.assertEqual(result['status'],'timeout')
    def test_cli_requires_execution_authorization(self):
        plan=self.root/'approved.json';h.save(plan,self.plan())
        proc=subprocess.run([sys.executable,str(SCRIPTS/'behavior.py'),'run',str(self.manifest),'--plan',str(plan),'--output-dir',str(self.dest)],capture_output=True,timeout=10)
        self.assertEqual(proc.returncode,2);self.assertFalse(self.dest.exists())
    def test_output_no_overwrite(self):
        self.dest.mkdir()
        with self.assertRaises(FileExistsError): self.execute()
    def test_unknown_optional_trace(self):
        self.mutate_adapter("Path(os.environ['SPA_TRACE_FILE']).unlink()")
        self.assertIsNone(self.execute()['cases'][0]['attempts'][0]['trace']['baseline'])
    def test_cli_plan_run_audit(self):
        script=str(SCRIPTS/'behavior.py');approved=self.root/'approved.json'
        def cli(*args):
            return subprocess.run([sys.executable,script,*map(str,args)],capture_output=True,text=True,timeout=40)
        p=cli('plan',self.manifest,'--output',approved);self.assertEqual(p.returncode,0,p.stderr)
        p=cli('run',self.manifest,'--plan',approved,'--output-dir',self.dest,'--execute-trusted-host-and-checks');self.assertEqual(p.returncode,0,p.stderr)
        report=json.loads(p.stdout);self.assertEqual(report['recorded_attempts'],6)
        p=cli('audit',self.dest);self.assertEqual(p.returncode,0,p.stderr);self.assertEqual(json.loads(p.stdout),report)
    def test_known_regression_with_incomplete_pair(self):
        self.mutate_adapter("if '2.0' in version: (root/'result.txt').write_text('broken')")
        self.execute();(self.dest/'slot-002.json').unlink()
        self.assertEqual(h.audit(self.dest)['status'],'regression')
    def test_reject_preseeded_telemetry(self):
        (self.root/'fixture/.spa-metrics.json').write_text('{}');self.reject()
    def test_opencode_adapter_command_and_version(self):
        adapter=SCRIPTS.parent/'behavior/adapters/opencode.py'
        spec=importlib.util.spec_from_file_location('host_opencode',adapter)
        m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
        workspace=self.root/'oc';workspace.mkdir()
        settings=self.root/'settings.json';settings.write_text(json.dumps({'opencode':{'model':'provider/model','version':'2.0.0','standalone':True}}))
        env={'SPA_WORKSPACE':str(workspace),'SPA_SKILL_DIR':str(workspace/'.opencode/skills/skill-prompt-architect'),'SPA_PROMPT_FILE':str(workspace/'prompt.md'),'SPA_TASK_FILE':str(self.root/'task.txt'),'SPA_SETTINGS_FILE':str(settings),'SPA_MODE':'Light'}
        executable=str(self.root/'opencode.exe')
        with patch.dict(os.environ,env), patch.object(m.shutil,'which',return_value=executable), patch.object(m.subprocess,'run') as mock:
            mock.side_effect=[subprocess.CompletedProcess([],0,stdout='2.0.0\n'),subprocess.CompletedProcess([],0)]
            self.assertEqual(m.main(),0)
            argv=mock.call_args.args[0];self.assertEqual(argv[:7],[executable,'run','--model','provider/model','--format','json','--file'])
            self.assertIn('--standalone',argv);self.assertNotIn('--auto',argv);self.assertNotIn('--continue',argv)
            mock.side_effect=[subprocess.CompletedProcess([],0,stdout='wrong')]
            with self.assertRaises(ValueError): m.main()
    def test_reject_nonfinite_json(self):
        self.manifest.write_text('{"schema":NaN}')
        with self.assertRaises(b.Invalid): self.plan()
    def test_reject_symlink_input(self):
        try: (self.root/'fixture/link').symlink_to(self.root/'adapter.py')
        except OSError: self.skipTest('symlinks unavailable')
        self.reject()

if __name__=='__main__': unittest.main()
