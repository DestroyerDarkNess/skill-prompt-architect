"""Planning tests over synthetic declared DAGs and observed-event attestations."""
import copy
import json
import subprocess
import sys
import unittest
from pathlib import Path
from test_requirements import ledger, handoff

SCRIPTS = Path(__file__).resolve().parents[1] / 'skills/skill-prompt-architect/scripts'
sys.path.insert(0, str(SCRIPTS))
import planning as p


def task(tid, kind='work', deps=(), rids=(), reads=(), writes=(), checks=(), approval=(), minutes=5):
    return dict(id=tid, title=tid, kind=kind, rationale='Necessary work or coordination.',
                requirement_ids=list(rids), depends_on=list(deps), reads=list(reads), writes=list(writes),
                approval_ids=list(approval), completion='Observe completion check.',
                acceptance=[dict(requirement_id=r, criterion=c) for r,c in checks],
                estimate_minutes=minutes, recovery=dict(policy='stop', max_attempts=1, instructions='Stop and report.'),
                prompt_fragment=None)


def fixture():
    b=ledger()
    return dict(schema=1, mode='Light', baseline=b, baseline_sha256=p.digest(b), handoff=None,
                critic=None, critic_sha256=None, final_milestone='M', tasks=[
                    task('A',rids=['R1'],writes=['clock'],minutes=5),
                    task('B',rids=['R2'],writes=['zone'],minutes=8),
                    task('I','integration',['A','B'],['R1','R2'],reads=['clock','zone'],writes=['api'],minutes=3),
                    task('V','verification',['I'],['R1','R2'],reads=['api'],checks=[('R1','Current time'),('R2','Valid zone')],minutes=2),
                    task('M','milestone',['V'],minutes=0)])


def event(t, action, auth=()):
    return dict(task_id=t,action=action,evidence_sha256='a'*64 if action in ('pass','fail') else None,
                authorization=list(auth),rationale='Observed or authorized event.')


def state(x=None, events=(), sources=()):
    x=fixture() if x is None else x
    return dict(schema=1,plan=x,plan_sha256=p.digest(x),authorization_sources=list(sources),events=list(events))


def gate_plan():
    x=fixture(); x['tasks'].append(task('G','approval',['A','B'],minutes=None)); x['tasks'][2].update(depends_on=['G'],approval_ids=['G']); return x


class PlanningTests(unittest.TestCase):
    def test_basic(self):
        y=p.plan(fixture()); self.assertEqual(y['status'],'plan_ready_attestation'); self.assertEqual(y['parallel_waves'],[['A','B'],['I'],['V'],['M']]); self.assertEqual(y['critical_path']['estimated_minutes'],13); self.assertEqual(y['critical_path']['representative_path'],['B','I','V','M'])
    def test_tie(self):
        x=fixture(); x['tasks'][0]['estimate_minutes']=8; self.assertEqual(p.plan(x)['critical_path']['critical_tasks'],['A','B','I','V','M'])
    def test_unknown_estimate(self):
        x=fixture(); x['tasks'][0]['estimate_minutes']=None; self.assertIsNone(p.plan(x)['critical_path'])
    def test_zero_work_duration(self):
        x=fixture(); x['tasks'][0]['estimate_minutes']=0
        with self.assertRaises(ValueError): p.plan(x)
    def test_bool_duration(self):
        x=fixture(); x['tasks'][0]['estimate_minutes']=True
        with self.assertRaises(ValueError): p.plan(x)
    def test_cycle(self):
        x=fixture(); x['tasks'][0]['depends_on']=['V']
        with self.assertRaises(ValueError): p.plan(x)
    def test_dangling_dep(self):
        x=fixture(); x['tasks'][0]['depends_on']=['missing']
        with self.assertRaises(ValueError): p.plan(x)
    def test_self_dependency(self):
        x=fixture(); x['tasks'][0]['depends_on']=['A']
        with self.assertRaises(ValueError): p.plan(x)
    def test_duplicate_task(self):
        x=fixture(); x['tasks'].append(copy.deepcopy(x['tasks'][0]))
        with self.assertRaises(ValueError): p.plan(x)
    def test_detached_task(self):
        x=fixture(); x['tasks'].append(task('Z',rids=['R1']))
        with self.assertRaises(ValueError): p.plan(x)
    def test_inactive_requirement(self):
        x=fixture(); x['tasks'][0]['requirement_ids']=['R3']
        with self.assertRaises(ValueError): p.plan(x)
    def test_exclusion(self):
        x=fixture(); x['tasks'][0]['requirement_ids']=['R4']
        with self.assertRaises(ValueError): p.plan(x)
    def test_unjustified_work(self):
        x=fixture(); x['tasks'][0]['requirement_ids']=[]
        with self.assertRaises(ValueError): p.plan(x)
    def test_missing_work(self):
        x=fixture(); x['tasks'][0]['requirement_ids']=['R2']; x['tasks'][2]['requirement_ids']=['R2']; self.assertEqual(p.plan(x)['status'],'blocked')
    def test_missing_check(self):
        x=fixture(); x['tasks'][3]['acceptance'].pop(); self.assertEqual(p.plan(x)['status'],'blocked')
    def test_unknown_check(self):
        x=fixture(); x['tasks'][3]['acceptance'][0]['criterion']='Other'
        with self.assertRaises(ValueError): p.plan(x)
    def test_premature_check(self):
        x=fixture(); x['tasks'][3]['depends_on']=['A','B']; x['tasks'][4]['depends_on']=['I','V']; self.assertIn('premature_verification',[f['code'] for f in p.plan(x)['findings']])
    def test_conflicting_writes(self):
        x=fixture(); x['tasks'][1]['writes']=['clock']; y=p.plan(x); self.assertEqual(y['parallel_waves'][:2],[['A'],['B']]); self.assertEqual(y['unordered_resource_conflicts'][0]['resources'],['clock'])
    def test_read_write(self):
        x=fixture(); x['tasks'][1]['reads']=['clock']; self.assertEqual(p.plan(x)['parallel_waves'][:2],[['A'],['B']])
    def test_read_read(self):
        x=fixture(); x['tasks'][0]['reads']=['shared']; x['tasks'][1]['reads']=['shared']; self.assertEqual(p.plan(x)['parallel_waves'][0],['A','B'])
    def test_gate(self):
        self.assertEqual(p.plan(gate_plan())['approval_gates'],['G'])
    def test_gate_bypass(self):
        x=gate_plan(); x['tasks'][2]['depends_on']=['A','B']; x['tasks'][4]['depends_on']=['V','G']
        with self.assertRaises(ValueError): p.plan(x)
    def test_stale_baseline(self):
        x=fixture(); x['baseline_sha256']='x'
        with self.assertRaises(ValueError): p.plan(x)
    def test_bound_prompt(self):
        x=fixture(); x['handoff']=handoff(x['baseline']);
        for t in x['tasks']: t['prompt_fragment']='Return local time.'
        self.assertEqual(p.plan(x)['status'],'plan_ready_attestation')
        x['tasks'][0]['prompt_fragment']='not in prompt'
        with self.assertRaises(ValueError): p.plan(x)
    def test_mode_mismatch(self):
        x=fixture(); x['handoff']=handoff(x['baseline']); x['mode']='Full'
        with self.assertRaises(ValueError): p.plan(x)
    def test_unbound_critic(self):
        x=fixture(); x['critic_sha256']='a'*64
        with self.assertRaises(ValueError): p.plan(x)
    def test_critic_integration(self):
        from test_critic import fixture as review, finding
        x=fixture(); x['handoff']=handoff(x['baseline']); x['critic']=review()
        for t in x['tasks']: t['prompt_fragment']='Return local time.'
        x['critic_sha256']=p.digest(x['critic']); self.assertEqual(p.plan(x)['status'],'plan_ready_attestation')
        finding(x['critic']); x['critic_sha256']=p.digest(x['critic']); self.assertEqual(p.plan(x)['status'],'blocked')
    def test_critic_hash_mismatch(self):
        from test_critic import fixture as review
        x=fixture(); x['handoff']=handoff(x['baseline']); x['critic']=review(); x['critic_sha256']='a'*64
        with self.assertRaises(ValueError): p.plan(x)
    def test_conditional_plan_status(self):
        from test_requirements import ambiguity
        x=fixture(); x['baseline']['ambiguities']=[ambiguity()]; x['baseline_sha256']=p.digest(x['baseline'])
        self.assertEqual(p.progress(state(x))['plan_status'],'conditional_attestation')
    def test_initial_progress(self):
        self.assertEqual(p.progress(state())['ready'],['A','B'])
    def test_no_early_start(self):
        with self.assertRaises(ValueError): p.progress(state(events=[event('I','start')]))
    def test_pass_requires_start(self):
        with self.assertRaises(ValueError): p.progress(state(events=[event('A','pass')]))
    def test_no_missing_evidence(self):
        e=event('A','pass'); e['evidence_sha256']=None
        with self.assertRaises(ValueError): p.progress(state(events=[event('A','start'),e]))
    def test_running_conflict(self):
        x=fixture(); x['tasks'][1]['writes']=['clock']
        with self.assertRaises(ValueError): p.progress(state(x,[event('A','start'),event('B','start')]))
    def test_complete(self):
        events=[event(t,a) for t in ['A','B','I','V','M'] for a in ['start','pass']]; self.assertEqual(p.progress(state(events=events))['status'],'completed_attestation')
    def test_failed_blocks_descendants(self):
        y=p.progress(state(events=[event('A','start'),event('A','fail')])); self.assertEqual(y['blocked'],['A','I','V','M']); self.assertEqual(y['ready'],['B'])
    def test_retry_bounds(self):
        x=fixture(); x['tasks'][0]['recovery'].update(policy='retry',max_attempts=2); events=[event('A','start'),event('A','fail')]; self.assertEqual(p.progress(state(x,events))['retryable'],['A']); events += [event('A','retry'),event('A','fail')]; self.assertEqual(p.progress(state(x,events))['status'],'blocked');
        with self.assertRaises(ValueError): p.progress(state(x,events+[event('A','retry')]))
    def test_manual_no_retry(self):
        x=fixture(); x['tasks'][0]['recovery']['policy']='manual'
        with self.assertRaises(ValueError): p.progress(state(x,[event('A','start'),event('A','fail'),event('A','retry')]))
    def test_approval_wait(self):
        x=gate_plan(); events=[event(t,a) for t in ['A','B'] for a in ['start','pass']]; self.assertEqual(p.progress(state(x,events))['awaiting_approval'],['G']);
        with self.assertRaises(ValueError): p.progress(state(x,events+[event('G','approve')]))
    def test_approval_and_denial(self):
        x=gate_plan(); events=[event(t,a) for t in ['A','B'] for a in ['start','pass']]; s=dict(id='U',kind='confirmation',text='Approve integration.'); anchor=dict(source_id='U',start=0,end=len(s['text']),quote=s['text']); self.assertEqual(p.progress(state(x,events+[event('G','approve',[anchor])],[s]))['ready'],['I']); self.assertIn('I',p.progress(state(x,events+[event('G','deny',[anchor])],[s]))['blocked'])
    def test_stale_plan_progress(self):
        x=state(); x['plan']['tasks'][0]['title']='changed'
        with self.assertRaises(ValueError): p.progress(x)
    def test_blocked_plan_progress(self):
        x=fixture(); x['tasks'][3]['acceptance'].pop()
        with self.assertRaises(ValueError): p.progress(state(x))
    def test_cli(self):
        result=subprocess.run([sys.executable,str(SCRIPTS/'planning.py'),'plan','-'],input=json.dumps(fixture()),text=True,capture_output=True,timeout=10); self.assertEqual(result.returncode,0,result.stderr); self.assertEqual(json.loads(result.stdout)['status'],'plan_ready_attestation')
    def test_cli_invalid(self):
        result=subprocess.run([sys.executable,str(SCRIPTS/'planning.py'),'plan','-'],input='{}',text=True,capture_output=True,timeout=10); self.assertEqual(result.returncode,1)

if __name__=='__main__': unittest.main()
