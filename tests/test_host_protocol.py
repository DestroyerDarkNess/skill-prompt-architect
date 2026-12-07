"""Portable host protocol regressions. No host executable, network or adapter."""
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

SCRIPTS = Path(__file__).resolve().parents[1] / 'skills/skill-prompt-architect/scripts'
sys.path.insert(0, str(SCRIPTS))
import behavior as h
import benchmark as b
import host_protocol as u


class PortableTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory(); self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        for name, version in [('old','1.0'),('new','2.0')]:
            d = self.root / name; d.mkdir()
            (d/'SKILL.md').write_text(f"---\nname: example\nmetadata:\n  version: '{version}'\n---\nOriginal rules {version}\n")
        (self.root/'fixture').mkdir(); (self.root/'fixture/seed.txt').write_text('fixture')
        for name in ('task','inventory','context','settings'):
            (self.root/(name+'.txt')).write_text(name)
        check = self.root/'check.py'; check.write_text("from pathlib import Path\nassert Path('result.txt').read_text() == 'ok'\n")
        self.write('case.json', {'case_id':'case','task_file':'task.txt','inventory_file':'inventory.txt','context_file':'context.txt','settings_file':'settings.txt','agent':'future-harness','model':'model-alias','environment':'controlled','harness_files':['check.py'],'checks':[{'id':'correct','argv':[sys.executable,str(check)],'timeout_seconds':5,'required':True}]})
        self.spec = {'schema':2,'experiment_id':'portable','execution':'native','trial_kind':'synthetic','baseline':{'version':'1.0','skill_dir':'old'},'candidate':{'version':'2.0','skill_dir':'new'},'skill_path':'some-new-host/skills/architect','repetitions':3,'cases':[{'case':'case.json','mode':'Light','fixture':'fixture','prompt':'prompt.md','artifacts':['result.txt']}]}
        self.manifest=self.root/'manifest.json'; self.dest=self.root/'run'; self.refresh()

    def write(self, name, obj):
        (self.root/name).write_text(json.dumps(obj), encoding='utf-8')

    def refresh(self):
        self.write('manifest.json',self.spec); self.plan=h.read_spec(self.manifest)[1]

    def prepare(self):
        return u.prepare(self.manifest,self.plan,self.dest)

    def receipt(self, prepared, status='pass', confirmed=True, session=None):
        return dict(prepared['receipt_template'],status=status,controls_confirmed=confirmed,session_id=session if session is not None else prepared['ticket']['slot']['slot'])

    def deliver(self, p, content='ok', external=False):
        folder=Path(p['workspace']) if not external else self.root/('export-'+p['ticket']['slot']['slot'])
        folder.mkdir(exist_ok=True)
        (folder/'result.txt').write_text(content); (folder/'prompt.md').write_text('master prompt')
        return folder

    def capture(self,p,receipt=None,external=None,authorized=True):
        return u.collect(self.manifest,self.dest,receipt or self.receipt(p),external,authorized)

    def test_portable_native_six_trials_no_adapter(self):
        self.assertNotIn('adapter_sha256',self.plan)
        for _ in range(6):
            p=self.prepare(); self.assertEqual((Path(p['workspace'])/'seed.txt').read_text(),'fixture'); self.deliver(p)
            self.assertEqual(self.capture(p)['status'],'captured')
        self.assertEqual(self.prepare()['status'],'complete')
        r=h.audit(self.dest); self.assertEqual(r['status'],'no-required-regression-observed'); self.assertEqual(r['recorded_attempts'],6)
        self.assertEqual(r['execution'],'native'); self.assertEqual(r['trial_kind'],'synthetic'); self.assertIsNone(r['adapter_kind'])
        self.assertEqual(r['cases'][0]['paired_metric_deltas']['host_wall_seconds'],{'pairs':0,'median':None})

    def test_external_import_regression_retained(self):
        self.spec['execution']='external'; self.refresh()
        for _ in range(2):
            p=self.prepare(); folder=self.deliver(p,'ok' if p['ticket']['slot']['side']=='baseline' else 'wrong', True)
            (folder/'unselected.txt').write_text('not imported')
            self.assertEqual(self.capture(p,external=folder)['status'],'captured')
            self.assertFalse((Path(p['workspace'])/'unselected.txt').exists())
            self.assertTrue((folder/'result.txt').exists())
        self.assertEqual(h.audit(self.dest)['status'],'regression')

    def test_explicit_authorization(self):
        p=self.prepare(); self.deliver(p)
        with self.assertRaises(b.Invalid): self.capture(p,authorized=False)
        self.assertEqual(h.audit(self.dest)['recorded_attempts'],0)

    def test_missing_artifact_recorded(self):
        p=self.prepare(); self.assertEqual(self.capture(p)['status'],'invalid-artifacts')
        self.assertEqual(h.audit(self.dest)['status'],'inconclusive')

    def test_failed_launch_no_session_and_no_authorization(self):
        p=self.prepare(); r=dict(self.receipt(p,'unavailable',False),session_id=None)
        self.assertEqual(self.capture(p,r,authorized=False)['status'],'host-unavailable')
        p=self.prepare(); r=dict(self.receipt(p,'timeout',False),session_id=None)
        self.assertEqual(self.capture(p,r,authorized=False)['status'],'host-timeout')
        self.assertEqual(h.audit(self.dest)['recorded_attempts'],2)

    def test_duplicate_sessions_and_wrong_ticket(self):
        p=self.prepare(); self.deliver(p); r=self.receipt(p); self.capture(p,r)
        q=self.prepare(); self.deliver(q)
        with self.assertRaises(b.Invalid): self.capture(q,r)
        with self.assertRaises(b.Invalid): self.capture(q,self.receipt(q,session=r['session_id']))

    def test_control_drift_stops(self):
        p=self.prepare(); self.deliver(p); (self.root/'task.txt').write_text('changed')
        self.assertEqual(self.capture(p)['status'],'control-drift')
        with self.assertRaises(b.Invalid): self.prepare()

    def test_skill_change_stops(self):
        p=self.prepare(); self.deliver(p); (Path(p['skill_dir'])/'SKILL.md').write_text('changed')
        self.assertEqual(self.capture(p)['status'],'control-drift')
        with self.assertRaises(b.Invalid): self.prepare()

    def test_reprepare_preserves_slot(self):
        p=self.prepare(); self.deliver(p)
        self.assertEqual(self.prepare()['ticket'],p['ticket'])
        self.assertTrue((Path(p['workspace'])/'result.txt').exists())

    def test_unconfirmed_pass_is_drift(self):
        p=self.prepare(); self.deliver(p)
        self.assertEqual(self.capture(p,self.receipt(p,confirmed=False),authorized=False)['status'],'control-drift')

    def test_mismatched_trace(self):
        p=self.prepare(); folder=self.deliver(p); (folder/'.spa-trace.json').write_text(json.dumps({'resolved_mode':'Full'}))
        self.assertEqual(self.capture(p)['status'],'mode-mismatch'); self.assertEqual(h.audit(self.dest)['recorded_attempts'],1)

    def test_external_link_rejected(self):
        self.spec['execution']='external'; self.refresh(); p=self.prepare(); folder=self.deliver(p,external=True)
        try: (folder/'link').symlink_to(self.root/'task.txt')
        except OSError: self.skipTest('symlinks unavailable')
        self.assertEqual(self.capture(p,external=folder)['status'],'invalid-artifacts')

    def test_reserved_telemetry_cannot_be_deliverable(self):
        self.spec['cases'][0]['artifacts']=['.spa-trace.json']; self.write('manifest.json',self.spec)
        with self.assertRaises(b.Invalid): h.read_spec(self.manifest)

    def test_observed_receipt_requires_evidence(self):
        p=self.prepare(); self.deliver(p)
        with self.assertRaises(b.Invalid): self.capture(p,dict(self.receipt(p),basis='host-observed'))

    def test_tampered_ticket_rejected(self):
        p=self.prepare(); self.deliver(p); self.capture(p)
        path=self.dest/'slot-001.ticket.json'; t=h.load(path); t['version']='bad'; path.write_text(json.dumps(t))
        with self.assertRaises(b.Invalid): h.audit(self.dest)

    def test_external_modified_workspace_blocks_capture(self):
        self.spec['execution']='external'; self.refresh(); p=self.prepare()
        (Path(p['workspace'])/'seed.txt').write_text('changed before import')
        folder=self.deliver(p,external=True)
        self.assertEqual(self.capture(p,external=folder)['status'],'control-drift')

    def test_missing_earlier_record_cannot_be_reissued(self):
        for _ in range(2):
            p=self.prepare(); self.deliver(p); self.capture(p)
        (self.dest/'slot-001.json').unlink()
        self.assertEqual(h.audit(self.dest)['status'],'inconclusive')
        with self.assertRaises(b.Invalid): self.prepare()

    def test_capabilities_unknown_not_guessed(self):
        r=u.capabilities({'schema':1,'observations':{}}); self.assertEqual(r['suggested_transport'],'undetermined'); self.assertFalse(r['local_checks_available_on_host'])
        obs={k:{'status':'available','evidence':'observed tool or user-confirmed export'} for k in ('skill_loading','file_read','file_write','independent_sessions')}
        self.assertEqual(u.capabilities({'schema':1,'observations':obs})['suggested_transport'],'native')
        obs['file_write']={'status':'unavailable','evidence':'no write tool'}; obs['artifact_export']={'status':'available','evidence':'export control'}
        self.assertEqual(u.capabilities({'schema':1,'observations':obs})['suggested_transport'],'external')
        with self.assertRaises(b.Invalid): u.capabilities({'schema':1,'observations':{'terminal':{'status':'available'}}})

    def test_cli_prepare_collect_audit(self):
        script=str(SCRIPTS/'behavior.py'); approved=self.root/'approved.json'
        def cli(*args):
            p=subprocess.run([sys.executable,script,*map(str,args)],capture_output=True,text=True,timeout=20)
            return p
        p=cli('plan',self.manifest,'--output',approved); self.assertEqual(p.returncode,0,p.stderr)
        p=cli('prepare',self.manifest,'--plan',approved,'--output-dir',self.dest); self.assertEqual(p.returncode,0,p.stderr)
        prepared=json.loads(p.stdout); self.deliver(prepared); self.write('receipt.json',self.receipt(prepared))
        p=cli('collect',self.manifest,'--directory',self.dest,'--receipt',self.root/'receipt.json','--execute-trusted-checks'); self.assertEqual(p.returncode,0,p.stderr)
        p=cli('audit',self.dest); self.assertEqual(p.returncode,3,p.stderr); self.assertEqual(json.loads(p.stdout)['recorded_attempts'],1)

if __name__=='__main__': unittest.main()
