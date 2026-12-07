"""Critic tests exercise declared review chains, not LLM judgment."""
import copy
import json
import subprocess
import sys
import unittest
from pathlib import Path

SCRIPTS = Path(__file__).resolve().parents[1] / 'skills/skill-prompt-architect/scripts'
sys.path.insert(0, str(SCRIPTS))
import critic as c
from research import digest
from test_requirements import handoff, ledger as baseline, anchor as user_anchor
from test_research import ledger as research_ledger, TODAY, ev
from test_strategy import fixture as strategy_ledger


def span(prompt, quote):
    start = prompt.index(quote)
    return dict(start=start, end=start+len(quote), quote=quote)


def proposal(b=None):
    h = handoff(b)
    return {k: h[k] for k in ('prompt','prompt_sha256','mappings','exclusion_guards','disclosed_ambiguities')}


def round_(p=None):
    return dict(round=1, previous_sha256=None, proposal=p or proposal(), review_method='same_agent_separate_pass',
                lenses=[dict(id=l,status='clear',rationale='Reviewed declared synthetic case.') for l in c.LENSES],
                findings=[], responses=[])


def fixture():
    b = baseline(); row = round_()
    return dict(schema=1,mode='Light',baseline=b,baseline_sha256=digest(b),research=None,research_sha256=None,
                strategy=None,strategy_sha256=None,max_rounds=2,rounds=[row],delivery_sha256=row['proposal']['prompt_sha256'])


def lens(row, key, status):
    next(l for l in row['lenses'] if l['id']==key)['status']=status


def finding(x, **kw):
    row=x['rounds'][-1]
    f=dict(id='F1',lens='architecture',severity='high',basis='textual',kind='defect',description='Potential defect.',
           impact='Material failure.',counterproposal='Repair the instruction.',validation='Acceptance case.',
           anchor=span(row['proposal']['prompt'],'Resolve timezone.'),requirement_ids=['R2'],claim_ids=[],upstream='none',binding=False)
    f.update(kw); row['findings'].append(f); lens(row,f['lens'],'findings'); return f


def next_round(x, disposition='fixed', change=True, **kw):
    prior=x['rounds'][-1]; p=copy.deepcopy(prior['proposal'])
    if change:
        p['prompt'] += ' Validate timezone against the country.' if len(x['rounds'])==1 else ' Recheck timezone.'
    p['prompt_sha256']=digest(p['prompt']); row=round_(p)
    row.update(round=len(x['rounds'])+1,previous_sha256=digest(prior))
    response=dict(id='F1',disposition=disposition,rationale='Re-reviewed synthetic concern.',
                  anchor=span(p['prompt'],'Validate timezone against the country.') if 'Validate timezone against the country.' in p['prompt'] else None,
                  claim_ids=[],authorization=[])
    response.update(kw); row['responses']=[response]; x['rounds'].append(row); x['delivery_sha256']=p['prompt_sha256']
    if disposition in ('open','escalate'): lens(row,x['rounds'][0]['findings'][0]['lens'],'findings')
    return row


def audit(x): return c.audit(x,TODAY)


def with_research(x):
    x['research']=research_ledger(); x['research_sha256']=digest(x['research']); return x


class CriticTests(unittest.TestCase):
    def test_clean(self): self.assertEqual(audit(fixture())['status'],'review_ready_attestation')
    def test_full(self):
        x=fixture(); x['mode']='Full'; self.assertEqual(audit(x)['mode'],'Full')
    def test_no_auto(self):
        x=fixture(); x['mode']='Auto'; self.assertRaises(ValueError,audit,x)
    def test_block_high(self):
        x=fixture(); finding(x); self.assertEqual(audit(x)['status'],'revision_required')
    def test_budget_exhaustion(self):
        x=fixture(); finding(x); x['max_rounds']=1; self.assertEqual(audit(x)['status'],'budget_exhausted')
    def test_fix(self):
        x=fixture(); finding(x); next_round(x); y=audit(x); self.assertEqual(y['status'],'review_ready_attestation'); self.assertEqual(y['closed_findings'][0]['disposition'],'fixed')
    def test_no_change_fix(self):
        x=fixture(); finding(x); next_round(x,change=False,anchor=span(x['rounds'][0]['proposal']['prompt'],'Return local time.')); self.assertRaises(ValueError,audit,x)
    def test_false_anchor(self):
        x=fixture(); f=finding(x); f['anchor']['quote']='fake'; self.assertRaises(ValueError,audit,x)
    def test_omission(self):
        x=fixture(); finding(x,kind='omission',anchor=None); self.assertEqual(audit(x)['status'],'revision_required')
    def test_unanchored_omission(self):
        x=fixture(); finding(x,kind='omission',anchor=None,requirement_ids=[]); self.assertRaises(ValueError,audit,x)
    def test_unknown_req(self):
        x=fixture(); finding(x,requirement_ids=['fake']); self.assertRaises(ValueError,audit,x)
    def test_low_advisory(self):
        x=fixture(); finding(x,severity='low'); self.assertEqual(audit(x)['status'],'conditional_attestation')
    def test_binding_low_blocks(self):
        x=fixture(); finding(x,severity='low',binding=True); self.assertEqual(audit(x)['status'],'revision_required')
    def test_binding_no_waiver(self):
        x=fixture(); finding(x,severity='low',binding=True); next_round(x,'accepted',authorization=[user_anchor(x['baseline']['brief']['inputs'][0])]); self.assertRaises(ValueError,audit,x)
    def test_low_security_blocks(self):
        x=fixture(); finding(x,severity='low',lens='security'); self.assertEqual(audit(x)['status'],'revision_required')
    def test_low_scope_blocks(self):
        x=fixture(); finding(x,severity='low',lens='scope'); self.assertEqual(audit(x)['status'],'revision_required')
    def test_missing_lens(self):
        x=fixture(); x['rounds'][0]['lenses'].pop(); self.assertRaises(ValueError,audit,x)
    def test_unknown_lens(self):
        x=fixture(); lens(x['rounds'][0],'feasibility','unknown'); self.assertIn('unknown_lens:feasibility',audit(x)['blockers'])
    def test_essential_not_applicable(self):
        x=fixture(); lens(x['rounds'][0],'scope','not_applicable'); self.assertRaises(ValueError,audit,x)
    def test_optional_not_applicable(self):
        x=fixture(); lens(x['rounds'][0],'architecture','not_applicable'); self.assertEqual(audit(x)['status'],'review_ready_attestation')
    def test_hide_finding(self):
        x=fixture(); finding(x); lens(x['rounds'][0],'architecture','clear'); self.assertRaises(ValueError,audit,x)
    def test_dropped_finding(self):
        x=fixture(); finding(x); next_round(x)['responses']=[]; self.assertRaises(ValueError,audit,x)
    def test_reopen(self):
        x=fixture(); x['max_rounds']=3; finding(x); next_round(x); next_round(x,'open'); y=audit(x); self.assertEqual(y['status'],'budget_exhausted'); self.assertFalse(y['closed_findings'])
    def test_closed_recheck_required(self):
        x=fixture(); x['max_rounds']=3; finding(x); next_round(x); next_round(x)['responses']=[]; self.assertRaises(ValueError,audit,x)
    def test_duplicate_finding(self):
        x=fixture(); f=finding(x); next_round(x)['findings']=[copy.deepcopy(f)]; self.assertRaises(ValueError,audit,x)
    def test_chain_mutation(self):
        x=fixture(); finding(x); next_round(x); x['rounds'][0]['findings'][0]['description']='Changed.'; self.assertRaises(ValueError,audit,x)
    def test_delivery_changed(self):
        x=fixture(); x['delivery_sha256']='0'*64; self.assertRaises(ValueError,audit,x)
    def test_prompt_changed(self):
        x=fixture(); x['rounds'][0]['proposal']['prompt']+=' extra'; self.assertRaises(ValueError,audit,x)
    def test_baseline_changed(self):
        x=fixture(); x['baseline']['requirements'][0]['statement']='changed'; self.assertRaises(ValueError,audit,x)
    def test_handoff_block(self):
        x=fixture(); x['rounds'][0]['proposal']['mappings'].pop(); self.assertIn('requirements_handoff',audit(x)['blockers'])
    def test_hypothesis(self):
        x=fixture(); finding(x,basis='hypothesis'); self.assertEqual(audit(x)['open_findings'][0]['evidence_status'],'unresolved_hypothesis')
    def test_external_evidence(self):
        x=with_research(fixture()); finding(x,basis='external',claim_ids=['C1']); self.assertEqual(audit(x)['open_findings'][0]['evidence_status'],'supported_attestation')
    def test_external_fix_unbacked(self):
        x=fixture(); finding(x,basis='external'); next_round(x); self.assertRaises(ValueError,audit,x)
    def test_external_fix_backed(self):
        x=with_research(fixture()); finding(x,basis='external',claim_ids=['C1']); next_round(x,claim_ids=['C1']); self.assertEqual(audit(x)['status'],'review_ready_attestation')
    def test_contradicted_evidence(self):
        x=with_research(fixture()); x['research']['claims'][0]['evidence']=[ev(stance='contradicts')]; x['research_sha256']=digest(x['research']); finding(x,basis='external',claim_ids=['C1']); self.assertEqual(audit(x)['open_findings'][0]['evidence_status'],'unresolved_hypothesis')
    def test_upstream_cannot_fix_in_place(self):
        x=fixture(); finding(x,upstream='requirements'); next_round(x); self.assertRaises(ValueError,audit,x)
    def test_escalation(self):
        x=fixture(); finding(x,upstream='requirements',severity='low'); next_round(x,'escalate'); self.assertEqual(audit(x)['status'],'budget_exhausted')
    def test_refute_text(self):
        x=fixture(); finding(x); next_round(x,'refuted',change=False,anchor=span(x['rounds'][0]['proposal']['prompt'],'Check valid zone.')); self.assertEqual(audit(x)['status'],'review_ready_attestation')
    def test_refute_without_basis(self):
        x=fixture(); finding(x,basis='hypothesis'); next_round(x,'refuted'); self.assertRaises(ValueError,audit,x)
    def test_no_high_acceptance(self):
        x=fixture(); finding(x); next_round(x,'accepted',authorization=[user_anchor(x['baseline']['brief']['inputs'][0])]); self.assertRaises(ValueError,audit,x)
    def test_low_accept_requires_user_anchor(self):
        x=fixture(); finding(x,severity='low'); next_round(x,'accepted'); self.assertRaises(ValueError,audit,x)
    def test_low_accept_attestation(self):
        x=fixture(); finding(x,severity='low'); next_round(x,'accepted',authorization=[user_anchor(x['baseline']['brief']['inputs'][0])]); self.assertEqual(audit(x)['status'],'conditional_attestation')
    def test_strategy_integration(self):
        x=with_research(fixture()); s=strategy_ledger(); x['strategy']=s; x['strategy_sha256']=digest(s); self.assertEqual(audit(x)['upstream']['strategy'],'review_ready_attestation')
    def test_strategy_mismatch(self):
        x=with_research(fixture()); s=strategy_ledger(); s['baseline_sha256']='0'*64; x['strategy']=s; x['strategy_sha256']=digest(s); self.assertRaises(ValueError,audit,x)
    def test_unselected_strategy(self):
        x=with_research(fixture()); s=strategy_ledger(); s['selection']['alternative_id']=None; x['strategy']=s; x['strategy_sha256']=digest(s); self.assertIn('upstream:strategy',audit(x)['blockers'])
    def test_no_raw_text_report(self):
        x=fixture(); finding(x); y=json.dumps(audit(x)); self.assertNotIn('Resolve timezone.',y); self.assertNotIn('Potential defect.',y)
    def test_cli_exit_codes(self):
        for x, code in [(fixture(),0),(dict(schema=1),1)]:
            run=subprocess.run([sys.executable,str(SCRIPTS/'critic.py'),'audit','-'],input=json.dumps(x),text=True,capture_output=True,timeout=10); self.assertEqual(run.returncode,code)
        x=fixture(); finding(x); run=subprocess.run([sys.executable,str(SCRIPTS/'critic.py'),'audit','-'],input=json.dumps(x),text=True,capture_output=True,timeout=10); self.assertEqual(run.returncode,2)


if __name__=='__main__': unittest.main()
