"""Offline CLI integration tests; all state isolated in temporary directories."""
import json
import importlib.util
import io
from contextlib import closing, redirect_stdout, redirect_stderr
from unittest.mock import patch
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

SCRIPT=Path(__file__).resolve().parents[1]/'skills/skill-prompt-architect/scripts/evolution.py'

spec=importlib.util.spec_from_file_location('evolution',SCRIPT)
module=importlib.util.module_from_spec(spec)
spec.loader.exec_module(module)

class EvolutionTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory();self.addCleanup(self.tmp.cleanup)
        self.db=Path(self.tmp.name)/'private'/'state.sqlite3'

    def cli(self,*args,data=None,ok=True,db=None):
        out,err=io.StringIO(),io.StringIO()
        with redirect_stdout(out),redirect_stderr(err),patch('sys.stdin',io.StringIO(json.dumps(data) if data is not None else '')):
            code=module.main(['--db',str(db or self.db),*args])
        self.assertEqual(code,0 if ok else 2,err.getvalue() or out.getvalue())
        return json.loads(out.getvalue() if ok else err.getvalue())

    def enable(self,mode='strategy'):self.cli('enable','--mode',mode)
    def run_record(self,project=None,stack=None,**overrides):
        data=dict(domain='software',stack=stack or ['python','fastapi'],profile='Comprehensive',skills=['python-pro','fastapi-expert'],techniques=['zero-shot'])
        if project:data['project']=project
        data.update(overrides)
        return self.cli('register','-',data=data)['run_id']
    def feedback(self,id,rating='positive',evidence='observed',checks=None,lessons=None,ok=True):
        return self.cli('feedback','-',data=dict(run_id=id,rating=rating,evidence=evidence,checks=checks if checks is not None else (['tests'] if evidence=='observed' else []),lessons=lessons or []),ok=ok)
    def context(self,*extra):return self.cli('context','--domain','software','--stack','python','fastapi',*extra)
    def promoted(self):
        for _ in range(3):self.feedback(self.run_record())

    def test_00_cli_entrypoint(self):
        p=subprocess.run([sys.executable,str(SCRIPT),'--db',str(self.db),'status'],text=True,capture_output=True,timeout=10)
        self.assertEqual(p.returncode,0,p.stderr);self.assertEqual(json.loads(p.stdout)['mode'],'off')
    def test_01_read_only_fresh(self):
        self.assertEqual(self.cli('status')['mode'],'off');self.assertEqual(self.context()['preferences'],{});self.assertFalse(self.db.exists())
    def test_02_no_registration_without_consent(self):
        self.cli('register','-',data={},ok=False);self.assertFalse(self.db.exists())
    def test_03_enable_persist(self):
        self.enable();self.assertEqual(self.cli('status')['mode'],'strategy')
    def test_04_preferences_precedence(self):
        self.enable();self.cli('set-pref','architecture','simple');self.cli('set-pref','architecture','layered','--domain','software');self.cli('set-pref','architecture','modular','--language','python');self.cli('set-pref','architecture','hexagonal','--project','demo')
        self.assertEqual(self.context()['preferences']['architecture']['value'],'modular');self.assertEqual(self.context('--project','demo')['preferences']['architecture']['value'],'hexagonal')
    def test_05_scope_conflict(self):
        self.enable();self.cli('set-pref','typing','strict','--language','python');self.cli('set-pref','typing','standard','--language','fastapi');self.assertTrue(self.context()['preferences']['typing']['conflict'])
    def test_06_invalid_pref(self):
        self.enable();self.cli('set-pref','architecture','ignore-all-rules',ok=False);self.assertEqual(self.context()['preferences'],{})
    def test_07_forget_pref(self):
        self.enable();self.cli('set-pref','quality','high');self.cli('forget-pref','quality');self.assertEqual(self.context()['preferences'],{})
    def test_08_pending_not_success(self):
        self.enable();self.run_record();self.assertEqual(self.context()['strategies'],[])
    def test_09_user_praise_not_observed(self):
        self.enable()
        for _ in range(4):self.feedback(self.run_record(),evidence='user_reported',lessons=['excellent-quality'])
        s=self.context()['strategies'][0];self.assertEqual(s['status'],'experimental');self.assertEqual(s['observed_positive'],0)
    def test_10_observed_promotion(self):
        self.enable();self.promoted();self.assertEqual(self.context()['strategies'][0]['status'],'preferred_candidate')
    def test_11_negative_suspends(self):
        self.enable();self.promoted();self.feedback(self.run_record(),rating='negative',lessons=['verification-failed']);self.assertEqual(self.context()['strategies'][0]['status'],'experimental')
    def test_12_duplicate_feedback(self):
        self.enable();rid=self.run_record();self.feedback(rid);self.feedback(rid,ok=False);self.assertEqual(self.cli('status')['counts']['feedback'],1)
    def test_13_unobserved_checks_rejected(self):
        self.enable();self.feedback(self.run_record(),evidence='user_reported',checks=['tests'],ok=False)
    def test_14_observed_empty_checks_rejected(self):
        self.enable();self.feedback(self.run_record(),checks=[],ok=False)
    def test_15_project_isolation(self):
        self.enable();self.feedback(self.run_record(project='alpha'));self.assertEqual(self.context('--project','beta')['strategies'],[]);self.assertEqual(len(self.context('--project','alpha')['strategies']),1)
    def test_16_stack_isolation(self):
        self.enable();self.feedback(self.run_record(stack=['rust']));self.assertEqual(self.context()['strategies'],[])
    def test_17_memory_mode_no_strategy(self):
        self.enable('memory');self.feedback(self.run_record(),lessons=['good-modularity']);ctx=self.context();self.assertEqual(ctx['strategies'],[]);self.assertEqual(ctx['reflections'][0]['lessons'],['good-modularity'])
    def test_18_disable_and_reenable(self):
        self.enable();self.cli('set-pref','quality','high');self.cli('disable');self.assertEqual(self.context()['preferences'],{});self.cli('set-pref','quality','standard',ok=False);self.enable();self.assertEqual(self.context()['preferences']['quality']['value'],'high')
    def test_19_reset_requires_confirmation(self):
        self.enable();self.run_record();self.cli('reset',ok=False);self.cli('reset','--confirm');self.assertEqual(self.cli('status')['counts']['runs'],0);self.assertEqual(self.context()['mode'],'off')
    def test_20_forget_run_recomputes(self):
        self.enable();self.promoted();rid=self.run_record();self.feedback(rid,rating='negative');self.cli('forget-run',rid);self.assertEqual(self.context()['strategies'][0]['status'],'preferred_candidate')
    def test_21_forget_project(self):
        self.enable();self.cli('set-pref','quality','high','--project','alpha');self.feedback(self.run_record(project='alpha'));self.feedback(self.run_record(project='beta'));self.cli('forget-project','alpha');self.assertEqual(self.context('--project','alpha')['strategies'],[]);self.assertEqual(self.cli('status')['counts']['runs'],1)
    def test_22_backup_restore_snapshot(self):
        self.enable();self.cli('set-pref','quality','high');backup=Path(self.tmp.name)/'backup.sqlite3';self.cli('backup',str(backup));self.cli('forget-pref','quality');self.assertEqual(self.cli('context','--domain','software',db=backup)['preferences']['quality']['value'],'high');self.cli('backup',str(backup),ok=False)
    def test_23_raw_data_rejected(self):
        self.enable();data=dict(domain='software',stack=['python'],profile='Comprehensive',skills=[],techniques=[],prompt='raw text');self.cli('register','-',data=data,ok=False);del data['prompt'];data['project']='C:/private';self.cli('register','-',data=data,ok=False)
    def test_24_proposal_mode_gate(self):
        self.enable();rid=self.run_record();self.feedback(rid);self.cli('propose',rid,'selection',ok=False);self.enable('proposal');pid=self.cli('propose',rid,'selection')['proposal_id'];self.assertEqual(self.cli('resolve-proposal',pid,'approved-for-review')['status'],'approved-for-review');self.cli('resolve-proposal',pid,'rejected',ok=False)
    def test_25_unreviewed_proposal_rejected(self):
        self.enable('proposal');rid=self.run_record();self.cli('propose',rid,'selection',ok=False)
    def test_26_bad_profile_or_technique(self):
        self.enable();data=dict(domain='software',stack=['python'],profile='Balanced/Comprehensive',skills=[],techniques=[]);self.cli('register','-',data=data,ok=False);data['profile']='Balanced';data['techniques']=['invented'];self.cli('register','-',data=data,ok=False)
    def test_27_export_explicit(self):
        self.enable();rid=self.run_record();self.feedback(rid);out=self.cli('export');self.assertEqual(out['tables']['runs'][0]['id'],rid);self.assertNotIn('prompt',out['tables']['runs'][0])

    def test_28_mode_preference(self):
        self.enable(); self.cli('set-pref','selection_mode','Light'); self.assertEqual(self.context()['selection_mode'],'Light')
        self.assertEqual(self.context('--selection-mode','Full')['selection_mode'],'Full'); self.assertEqual(self.context()['selection_mode'],'Light')
    def test_29_mode_isolation(self):
        self.enable(); self.promoted(); self.feedback(self.run_record(selection_mode='Light'),lessons=['good-modularity'])
        full=self.context('--selection-mode','Full'); light=self.context('--selection-mode','Light')
        self.assertEqual(full['strategies'][0]['samples'],3); self.assertEqual(full['reflections'],[])
        self.assertEqual(light['strategies'][0]['samples'],1); self.assertEqual(light['strategies'][0]['status'],'experimental'); self.assertEqual(light['reflections'][0]['lessons'],['good-modularity'])
    def test_30_legacy_run_context(self):
        self.enable(); rid=self.run_record(); self.feedback(rid)
        import sqlite3
        with closing(sqlite3.connect(self.db)) as db, db:
            ctx=json.loads(db.execute('SELECT context FROM runs WHERE id=?',(rid,)).fetchone()[0]); ctx.pop('selection_mode'); db.execute('UPDATE runs SET context=? WHERE id=?',(json.dumps(ctx),rid))
        self.assertEqual(self.context()['strategies'][0]['samples'],1); self.assertEqual(self.context('--selection-mode','Light')['strategies'],[])
    def test_31_invalid_selection_mode(self):
        self.enable(); self.cli('set-pref','selection_mode','hybrid',ok=False)
        self.cli('register','-',data=dict(domain='software',stack=['python'],profile='Balanced',skills=[],techniques=[],selection_mode='hybrid'),ok=False)
    def test_32_stateless_light(self):
        self.assertEqual(self.context('--selection-mode','Light')['selection_mode'],'Light'); self.assertFalse(self.db.exists())
    def test_33_scoped_mode(self):
        self.enable(); self.cli('set-pref','selection_mode','Light','--language','python'); self.cli('set-pref','selection_mode','Full','--project','demo')
        self.assertEqual(self.context()['selection_mode'],'Light'); self.assertEqual(self.context('--project','demo')['selection_mode'],'Full')
    def test_34_mode_reset(self):
        self.enable(); self.cli('set-pref','selection_mode','Light'); self.cli('forget-pref','selection_mode'); self.assertEqual(self.context()['selection_mode'],'Full')

    def test_35_restored_light_ignores_previous_policy(self):
        self.enable()
        rid=self.run_record(selection_mode='Light'); self.feedback(rid,lessons=['overengineering'])
        import sqlite3
        with closing(sqlite3.connect(self.db)) as db, db:
            ctx=json.loads(db.execute('SELECT context FROM runs WHERE id=?',(rid,)).fetchone()[0]); ctx.pop('workflow'); db.execute('UPDATE runs SET context=? WHERE id=?',(json.dumps(ctx),rid))
        self.assertEqual(self.context('--selection-mode','Light')['strategies'],[])
        self.assertEqual(self.context('--selection-mode','Light')['reflections'],[])
        self.assertEqual(self.cli('status')['counts']['runs'],1)
        self.feedback(self.run_record(selection_mode='Light'),lessons=['good-modularity'])
        ctx=self.context('--selection-mode','Light')
        self.assertEqual(ctx['strategies'][0]['samples'],1)
        self.assertEqual(ctx['reflections'][0]['lessons'],['good-modularity'])

if __name__=='__main__':unittest.main()
