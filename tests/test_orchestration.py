"""Integration regressions across original validators and shared orchestration gates."""
import datetime as dt
import json
import subprocess
import sys
import unittest
from pathlib import Path
from test_requirements import ledger as baseline, handoff
from test_research import ledger as original_research, decision as research_decision, claim as research_claim
from test_strategy import fixture as strategy_ledger
from test_critic import fixture as critic_ledger, finding
from test_planning import fixture as planning_ledger
from test_consistency import ledger as consistency_ledger
from test_context_budget import ledger as budget_ledger
from test_skill_gaps import ledger as gaps_ledger

SCRIPTS = Path(__file__).resolve().parents[1] / 'skills/skill-prompt-architect/scripts'
sys.path.insert(0, str(SCRIPTS))
import orchestration as o
from research import digest


TODAY = dt.datetime.now(dt.timezone.utc).date()


def research_ledger():
    data = original_research()
    for source in data['sources']:
        source['observed_on'] = TODAY.isoformat()
    return data


def request(signals=(), modules=(), **kwargs):
    return dict(dict(schema=1, scope='fixture', requested_mode='Light', resolved_mode='Light',
                     policy='adaptive', signals=list(signals), requested_modules=list(modules), research_access='public'), **kwargs)


def stages(x):
    return [s['id'] for s in o.plan(x)['stages']]


def delivery(r=None):
    r = request() if r is None else r
    b, h = baseline(), handoff()
    h['mode'] = r['resolved_mode']
    p = h['prompt']; ph = digest(p)
    c = critic_ledger(); c['mode'] = r['resolved_mode']
    s = strategy_ledger(); s['research'] = research_ledger(); s['research_sha256'] = digest(s['research'])
    g = planning_ledger(); g['mode'] = r['resolved_mode']; g['handoff'] = h
    for t in g['tasks']: t['prompt_fragment'] = 'Return local time.'
    budget = budget_ledger(); budget.update(mode=r['resolved_mode'], count_method='target_tokenizer')
    gaps = gaps_ledger(); gaps['mode'] = r['resolved_mode']
    active = stages(r)
    for name, payload in [('research', research_ledger()), ('strategy', s)]:
        if name in active:
            c[name] = payload; c[name + '_sha256'] = digest(payload)
    if 'critic' in active:
        g['critic'] = c; g['critic_sha256'] = digest(c)
    all_ledgers = dict(requirements=b, handoff=h, research=research_ledger(), strategy=s, critic=c, planning=g,
                       consistency=dict(ledger=consistency_ledger(), prompt_sha256=ph),
                       context_budget=dict(ledger=budget, prompt_sha256=ph, final_tokens=40, count_method='target_tokenizer'),
                       skill_gaps=gaps)
    selected = {k:v for k,v in all_ledgers.items() if k in active or (k=='handoff' and 'requirements' in active)}
    return dict(schema=1, request=r, plan_sha256=digest(o.plan(r)), prompt=p, ledgers=selected,
                mode_audit=dict(mode=r['resolved_mode'], prompt_sha256=ph, status='pass', summary='Synthetic original audit.'))


def audit(x): return o.audit(x, TODAY)


class OrchestrationTests(unittest.TestCase):
    def test_simple(self): self.assertEqual(stages(request()), ['engine','final_handoff'])
    def test_direct(self): self.assertEqual(stages(request(o.SIGNALS, policy='direct')), ['engine','final_handoff'])
    def test_explicit_module(self): self.assertEqual(stages(request(modules=['planning'],policy='direct')), ['requirements','engine','planning','final_handoff'])
    def test_research(self): self.assertEqual(stages(request(['external_facts'])), ['requirements','research','engine','final_handoff'])
    def test_strategy_dependencies(self): self.assertEqual(stages(request(['material_alternatives'])), ['requirements','research','strategy','engine','final_handoff'])
    def test_cross_system(self): self.assertEqual(stages(request(['cross_system'])), ['requirements','engine','planning','critic','consistency','final_handoff'])
    def test_all(self): self.assertEqual(stages(request(o.SIGNALS)), ['requirements','research','strategy','skill_gaps','engine','planning','context_budget','critic','consistency','final_handoff'])
    def test_no_network(self): self.assertEqual(o.plan(request(['external_facts'],research_access='local'))['status'],'blocked')
    def test_local_research(self): self.assertEqual(o.plan(request(['environment_facts'],research_access='local'))['status'],'planned')
    def test_no_research_access(self): self.assertEqual(o.plan(request(modules=['strategy'],research_access='none'))['status'],'blocked')
    def test_gap_advisory(self):
        p=o.plan(request(['specialist_gap'],research_access='none')); self.assertEqual(p['status'],'planned'); self.assertTrue(p['advisories'])
    def test_requested_gap_block(self): self.assertEqual(o.plan(request(modules=['skill_gaps'],research_access='local'))['status'],'blocked')
    def test_mode_switch(self): self.assertRaises(ValueError,o.plan,request(resolved_mode='Full'))
    def test_auto_preserved(self): self.assertEqual(o.plan(request(requested_mode='Auto',resolved_mode='Full'))['mode'],'Full')
    def test_default_resolved(self): self.assertEqual(o.plan(request(requested_mode=None,resolved_mode='Full'))['mode'],'Full')
    def test_unknown_signal(self): self.assertRaises(ValueError,o.plan,request(['guess']))
    def test_duplicate_signal(self): self.assertRaises(ValueError,o.plan,request(['high_impact','high_impact']))
    def test_no_automatic_experiment(self): self.assertRaises(ValueError,o.plan,request(modules=['optimization']))
    def test_simple_delivery(self): self.assertEqual(audit(delivery())['status'],'review_ready_attestation')
    def test_full_delivery(self): self.assertEqual(audit(delivery(request(requested_mode='Full',resolved_mode='Full')))['mode'],'Full')
    def test_requirements_delivery(self): self.assertEqual(audit(delivery(request(modules=['requirements'])))['status'],'review_ready_attestation')
    def test_all_delivery(self): self.assertEqual(audit(delivery(request(o.SIGNALS)))['status'],'review_ready_attestation')
    def test_missing_ledger(self):
        x=delivery(request(['cross_system'])); del x['ledgers']['consistency']; self.assertIn('missing:consistency',audit(x)['blockers'])
    def test_unplanned_ledger(self):
        x=delivery(); x['ledgers']['research']=research_ledger(); self.assertRaises(ValueError,audit,x)
    def test_stale_plan(self):
        x=delivery(); x['request']['signals']=['cross_system']; self.assertRaises(ValueError,audit,x)
    def test_missing_mode_audit(self):
        x=delivery(); x['mode_audit']=None; self.assertEqual(audit(x)['status'],'blocked')
    def test_failed_mode_audit(self):
        x=delivery(); x['mode_audit']['status']='fail'; self.assertEqual(audit(x)['status'],'blocked')
    def test_final_prompt_edited(self):
        x=delivery(request(modules=['requirements'])); x['prompt']+=' Extra.'; x['mode_audit']['prompt_sha256']=digest(x['prompt']); self.assertRaises(ValueError,audit,x)
    def test_baseline_scope(self):
        x=delivery(request(modules=['requirements'],scope='other')); self.assertRaises(ValueError,audit,x)
    def test_missing_trace(self):
        x=delivery(request(modules=['requirements'])); x['ledgers']['handoff']['mappings'].pop(); self.assertEqual(audit(x)['status'],'blocked')
    def test_research_block(self):
        x=delivery(request(['external_facts'])); x['ledgers']['research']['claims']=[]; self.assertEqual(audit(x)['status'],'blocked')
    def test_research_outside_scope(self):
        x=delivery(request(['external_facts'])); r=x['ledgers']['research']; d=research_decision(); d['requirement_ids']=['R3']; r['claims'].append(research_claim('C2')); r['decisions']=[d]; self.assertIn('research:decision_outside_active_scope:D1',audit(x)['blockers'])
    def test_strategy_research_conflict(self):
        x=delivery(request(['material_alternatives'])); r=x['ledgers']['research']; d=research_decision(); d['alternatives'][0].update(id='B'); d['alternatives'][1].update(id='A'); d['selected']='B'; r['claims'].append(research_claim('C2')); r['decisions']=[d]; s=x['ledgers']['strategy']; s['research']=r; s['research_sha256']=digest(r); self.assertIn('strategy:research_selection_conflict:D1',audit(x)['blockers'])
    def test_strategy_unresolved(self):
        x=delivery(request(['material_alternatives'])); x['ledgers']['strategy']['selection']['alternative_id']=None; self.assertEqual(audit(x)['status'],'blocked')
    def test_critic_objection(self):
        x=delivery(request(modules=['critic'])); finding(x['ledgers']['critic']); self.assertEqual(audit(x)['status'],'blocked')
    def test_planning_final_required(self):
        x=delivery(request(modules=['planning'])); x['ledgers']['planning']['handoff']=None; self.assertRaises(ValueError,audit,x)
    def test_consistency_failure(self):
        x=delivery(request(modules=['consistency'])); x['ledgers']['consistency']['ledger']['acceptance'][0]['value']=190; self.assertEqual(audit(x)['status'],'blocked')
    def test_context_estimate(self):
        x=delivery(request(['context_limit'])); x['ledgers']['context_budget']['count_method']='estimate'; self.assertIn('context:unverified_token_count',audit(x)['blockers'])
    def test_context_overflow(self):
        x=delivery(request(['context_limit'])); x['ledgers']['context_budget']['final_tokens']=51; self.assertIn('context:final_prompt_over_budget',audit(x)['blockers'])
    def test_context_hash(self):
        x=delivery(request(['context_limit'])); x['ledgers']['context_budget']['prompt_sha256']='x'; self.assertRaises(ValueError,audit,x)
    def test_critic_upstream_mismatch(self):
        x=delivery(request(['external_facts','high_impact'])); x['ledgers']['critic']['research_sha256']=None; self.assertRaises(ValueError,audit,x)
    def test_plan_critic_mismatch(self):
        x=delivery(request(['cross_system'])); x['ledgers']['planning']['critic_sha256']=None; self.assertRaises(ValueError,audit,x)
    def test_cli(self):
        p=subprocess.run([sys.executable,str(SCRIPTS/'orchestration.py'),'plan','-'], input=json.dumps(request()),text=True,capture_output=True,timeout=10); self.assertEqual(p.returncode,0); self.assertEqual(json.loads(p.stdout)['status'],'planned')

if __name__=='__main__': unittest.main()
