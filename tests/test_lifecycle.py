"""Project lifecycle selection, portable review, and actual orchestration CLI handoff."""
import copy
import json
from pathlib import Path
import subprocess
import sys
import unittest

SCRIPTS = Path(__file__).resolve().parents[1]/'skills/skill-prompt-architect/scripts'
sys.path.insert(0, str(SCRIPTS))
import lifecycle as l
import orchestration as o
import routing
from research import digest


def request(**kw):
    return dict(dict(schema=1, scope='fixture', requested=None, state='existing', change='evolve',
                     inspection='observed', basis='Existing routes, repository and tests inspected.'), **kw)


def delivery(r):
    p = l.plan(r)
    # Synthetic text for mechanical tests; semantic adequacy is reviewed by the host.
    fragments = ['Instruction for ' + k + '.' for k in p['obligations']]
    prompt = '\n'.join(fragments) or 'Complete the requested task.'
    return dict(schema=1, request=r, plan_sha256=digest(p), prompt=prompt,
                mappings=[dict(id=k, fragment=f) for k,f in zip(p['obligations'],fragments)],
                review=dict(status='pass', prompt_sha256=digest(prompt), summary='Synthetic host review.'))


def orchestration(r=None, mode=None, policy='adaptive'):
    r = r or request()
    resolved = routing.route(dict(requested=mode, signals=['narrow-edit']))['selection_mode']
    req = dict(schema=2, scope=r['scope'], lifecycle=r, requested_mode=mode,
               resolved_mode=resolved, policy=policy, signals=[], requested_modules=[], research_access='none')
    p = o.plan(req); d = delivery(r); prompt = d['prompt']
    ledgers = {'lifecycle':d} if p['lifecycle']['branch'] != 'NotApplicable' else {}
    return dict(schema=2, request=req, plan_sha256=digest(p), prompt=prompt, ledgers=ledgers,
                mode_audit=dict(mode=resolved, prompt_sha256=digest(prompt), status='pass', summary='Synthetic mode review.'))


class LifecycleTests(unittest.TestCase):
    def test_hybrid_default_brownfield(self):
        p=l.plan(request()); self.assertEqual((p['policy'],p['branch']),('Hybrid','Brownfield')); self.assertEqual(p['status'],'planned')
    def test_hybrid_default_greenfield(self):
        p=l.plan(request(state='new',change='build',inspection='supplied')); self.assertEqual((p['policy'],p['branch']),('Hybrid','Greenfield'))
    def test_hybrid_default_hybrid(self):
        p=l.plan(request(change='extend')); self.assertEqual(p['branch'],'Hybrid'); self.assertIn('integration_and_migration',p['obligations'])
    def test_explicit_greenfield(self): self.assertEqual(l.plan(request(requested='Greenfield',state='new',change='build'))['branch'],'Greenfield')
    def test_explicit_brownfield(self): self.assertEqual(l.plan(request(requested='Brownfield'))['branch'],'Brownfield')
    def test_explicit_hybrid_narrow(self): self.assertEqual(l.plan(request(requested='Hybrid'))['branch'],'Brownfield')
    def test_greenfield_existing_blocks(self): self.assertEqual(l.plan(request(requested='Greenfield'))['status'],'blocked')
    def test_brownfield_new_blocks(self): self.assertEqual(l.plan(request(requested='Brownfield',state='new',change='build'))['status'],'blocked')
    def test_brownfield_extension_blocks(self): self.assertEqual(l.plan(request(requested='Brownfield',change='extend'))['status'],'blocked')
    def test_existing_build_blocks(self): self.assertEqual(l.plan(request(change='build'))['status'],'blocked')
    def test_new_evolve_blocks(self): self.assertEqual(l.plan(request(state='new'))['status'],'blocked')
    def test_unknown_conditional(self):
        p=l.plan(request(state='unknown',change='unknown',inspection='unavailable')); self.assertEqual(p['branch'],'Unresolved'); self.assertEqual(p['status'],'conditional'); self.assertIn('inspect_before_selection',p['obligations'])
    def test_supplied_baseline_conditional(self): self.assertEqual(l.plan(request(inspection='supplied'))['status'],'conditional')
    def test_known_unavailable_reject(self): self.assertRaises(ValueError,l.plan,request(inspection='unavailable'))
    def test_nonproject(self): self.assertEqual(l.plan(request(state='not_applicable',change='not_applicable',inspection='unavailable'))['obligations'],[])
    def test_nonproject_explicit_reject(self): self.assertRaises(ValueError,l.plan,request(requested='Hybrid',state='not_applicable',change='not_applicable'))
    def test_inconsistent_applicability(self): self.assertRaises(ValueError,l.plan,request(state='not_applicable'))
    def test_invalid_policy(self): self.assertRaises(ValueError,l.plan,request(requested='Auto'))
    def test_audit_ready(self): self.assertEqual(l.audit(delivery(request()))['status'],'review_ready_attestation')
    def test_audit_conditional(self): self.assertEqual(l.audit(delivery(request(inspection='supplied')))['status'],'conditional_attestation')
    def test_audit_conflict_blocks(self): self.assertEqual(l.audit(delivery(request(requested='Greenfield')))['status'],'blocked')
    def test_missing_mapping(self):
        d=delivery(request()); del d['mappings'][0]; self.assertIn('missing:inspect_existing',l.audit(d)['blockers'])
    def test_duplicate_mapping(self):
        d=delivery(request()); d['mappings'].append(d['mappings'][0]); self.assertRaises(ValueError,l.audit,d)
    def test_fabricated_fragment(self):
        d=delivery(request()); d['mappings'][0]['fragment']='Not present.'; self.assertRaises(ValueError,l.audit,d)
    def test_changed_request(self):
        d=delivery(request()); d['request']['basis']='Changed.'; self.assertRaises(ValueError,l.audit,d)
    def test_changed_prompt(self):
        d=delivery(request()); d['prompt']+=' Unreviewed.'; self.assertRaises(ValueError,l.audit,d)
    def test_missing_review(self):
        d=delivery(request()); d['review']=None; self.assertEqual(l.audit(d)['status'],'blocked')
    def test_failed_review(self):
        d=delivery(request()); d['review']['status']='fail'; self.assertEqual(l.audit(d)['status'],'blocked')
    def test_independent_modes_and_branches(self):
        for r in (request(),request(state='new',change='build'),request(change='extend')):
            for m in ('Light','Full','Auto',None):
                for policy in ('direct','adaptive'):
                    with self.subTest(r=r,m=m,policy=policy):
                        d=orchestration(r,m,policy); p=o.plan(d['request']); self.assertEqual(p['lifecycle']['branch'],l.plan(r)['branch']); self.assertEqual(p['mode'],m if m in ('Light','Full') else 'Light'); self.assertEqual(o.audit(d)['status'],'review_ready_attestation'); self.assertEqual([s['id'] for s in p['stages']],['lifecycle','engine','final_handoff'])
    def test_new_missing_lifecycle(self):
        d=orchestration(); del d['request']['lifecycle']; self.assertRaises(ValueError,o.audit,d)
    def test_new_missing_ledger(self):
        d=orchestration(); del d['ledgers']['lifecycle']; self.assertIn('missing:lifecycle',o.audit(d)['blockers'])
    def test_mismatched_scope(self):
        d=orchestration(); d['request']['lifecycle']['scope']='other'; self.assertRaises(ValueError,o.plan,d['request'])
    def test_mismatched_prompt(self):
        d=orchestration(); d['ledgers']['lifecycle']['prompt']+=' Different.'; self.assertRaises(ValueError,o.audit,d)
    def test_mismatched_request(self):
        d=orchestration(); d['ledgers']['lifecycle']=delivery(request(change='extend')); self.assertRaises(ValueError,o.audit,d)
    def test_conflict_blocks_orchestration(self): self.assertEqual(o.audit(orchestration(request(requested='Greenfield')))['status'],'blocked')
    def test_conditional_orchestration(self): self.assertEqual(o.audit(orchestration(request(inspection='supplied')))['status'],'conditional_attestation')
    def test_nonproject_orchestration(self):
        d=orchestration(request(state='not_applicable',change='not_applicable')); self.assertEqual(o.audit(d)['status'],'review_ready_attestation'); self.assertEqual([s['id'] for s in o.plan(d['request'])['stages']],['engine','final_handoff'])
    def test_schema_mismatch(self):
        d=orchestration(); d['schema']=1; self.assertRaises(ValueError,o.audit,d)
    def test_cli_real_handoff(self):
        d=orchestration(); p=subprocess.run([sys.executable,str(SCRIPTS/'orchestration.py'),'audit','-'],input=json.dumps(d),capture_output=True,text=True,timeout=15); self.assertEqual(p.returncode,0,p.stderr); self.assertEqual(json.loads(p.stdout)['reports']['lifecycle'],'review_ready_attestation')
    def test_lifecycle_cli_real(self):
        p=subprocess.run([sys.executable,str(SCRIPTS/'lifecycle.py'),'plan','-'],input=json.dumps(request()),capture_output=True,text=True,timeout=15); self.assertEqual(p.returncode,0,p.stderr); self.assertEqual(json.loads(p.stdout)['branch'],'Brownfield')


if __name__ == '__main__': unittest.main()
