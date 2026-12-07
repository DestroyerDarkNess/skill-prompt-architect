"""Strategy and feasibility regression fixtures; no external facts or model calls."""
import copy
import datetime as dt
import json
import subprocess
import sys
import unittest
from pathlib import Path

from test_requirements import ledger as requirements_ledger, anchor, ambiguity, refresh
from test_research import ledger as research_ledger, source, ev

SCRIPTS = Path(__file__).resolve().parents[1] / 'skills/skill-prompt-architect/scripts'
sys.path.insert(0, str(SCRIPTS))
import strategy as s
from research import digest

TODAY = dt.date(2026, 12, 7)


def criterion(cid, kind, rids, unit=None, limit=None):
    return dict(id=cid, label=cid, kind=kind, requirement_ids=rids, unit=unit,
                limit=limit, rationale='Synthetic requirement relationship.')


def assessment(cid, value, claims=('C1',)):
    return dict(id=cid, value=value, claim_ids=list(claims), rationale='Synthetic evidence assessment.')


def alternative(aid, price, latency):
    return dict(id=aid, label=aid, description='Synthetic option.',
                assessments=[assessment('function', True), assessment('scope', True),
                             assessment('budget', price), assessment('latency', latency),
                             assessment('cost', price)],
                dimensions=[dict(id=d, status='feasible', rationale='Synthetic observation.', claim_ids=['C1']) for d in s.DIMENSIONS], risks=[])


def risk(**kwargs):
    return dict(dict(id='K1', dimension='security', description='Synthetic exposure.', inherent='high', residual='low',
                     state='controlled', treatment='Control observed.', claim_ids=['C1'],
                     validation='Verify control in acceptance harness.', authorization=[]), **kwargs)


def fixture():
    b, r = requirements_ledger(), research_ledger()
    x = dict(schema=1, baseline=b, baseline_sha256=digest(b), research=r, research_sha256=digest(r),
                criteria=[criterion('function','required',['R1','R2']), criterion('scope','required',['R3','R4']),
                          criterion('budget','maximum',['R1'],'USD/month',10), criterion('latency','minimize',['R1'],'ms'),
                          criterion('cost','minimize',['R1'],'USD/month')],
                alternatives=[alternative('A',2,10), alternative('B',5,20)],
                selection=dict(alternative_id='A', rationale='Synthetic selection rationale.', authorization=[]))
    x['criteria_sha256']=digest(x['criteria'])
    return x


def compare(x):
    return s.strategy(x,TODAY)


def set_value(x, alt, cid, value):
    next(a for a in x['alternatives'][alt]['assessments'] if a['id']==cid)['value']=value


class StrategyTests(unittest.TestCase):
    def test_dominance(self):
        y=compare(fixture()); self.assertEqual(y['frontier'],['A']); self.assertEqual(y['status'],'review_ready_attestation')
    def test_hard_budget_not_compensated(self):
        x=fixture(); set_value(x,0,'budget',11); set_value(x,0,'latency',0); x['selection']['alternative_id']='B'
        y=compare(x); self.assertEqual(y['frontier'],['B']); self.assertEqual(y['alternatives'][0]['status'],'infeasible_attestation')
    def test_budget_boundary(self):
        x=fixture(); set_value(x,0,'budget',10); self.assertEqual(compare(x)['alternatives'][0]['criteria']['budget'],'pass')
    def test_minimum_boundary(self):
        x=fixture(); x['criteria'][2]['kind']='minimum'; x['criteria'][2]['limit']=2; x['criteria_sha256']=digest(x['criteria']); self.assertEqual(compare(x)['alternatives'][0]['criteria']['budget'],'pass')
        set_value(x,0,'budget',1); self.assertEqual(compare(x)['alternatives'][0]['criteria']['budget'],'fail')
    def test_scope_failure(self):
        x=fixture(); set_value(x,0,'scope',False); self.assertIn('selection_not_on_frontier',compare(x)['blockers'])
    def test_missing_scope(self):
        x=fixture(); x['criteria'][1]['requirement_ids']=['R4']; x['criteria_sha256']=digest(x['criteria'])
        with self.assertRaises(ValueError): compare(x)
    def test_scope_numeric_rejected(self):
        x=fixture(); x['criteria'][2]['requirement_ids']=['R4']; x['criteria_sha256']=digest(x['criteria'])
        with self.assertRaises(ValueError): compare(x)
    def test_preference_outside_scope(self):
        x=fixture(); x['criteria'][3]['requirement_ids']=['R3']; x['criteria_sha256']=digest(x['criteria'])
        with self.assertRaises(ValueError): compare(x)
    def test_unknown_competitor_blocks(self):
        x=fixture(); set_value(x,1,'function',None); self.assertIn('unresolved_alternatives',compare(x)['blockers'])
    def test_no_evidence_is_unknown(self):
        x=fixture(); x['alternatives'][0]['assessments'][0]['claim_ids']=[]; self.assertEqual(compare(x)['alternatives'][0]['criteria']['function'],'unknown')
    def test_dangling_claim(self):
        x=fixture(); x['alternatives'][0]['assessments'][0]['claim_ids']=['missing']
        with self.assertRaises(ValueError): compare(x)
    def test_missing_preference_blocks(self):
        x=fixture(); set_value(x,1,'latency',None); self.assertIn('incomplete_preferences',compare(x)['blockers'])
    def test_tradeoff_not_arbitrary(self):
        x=fixture(); set_value(x,1,'latency',1); x['selection']['alternative_id']=None
        y=compare(x); self.assertEqual(y['status'],'tradeoff_required'); self.assertEqual(y['frontier'],['A','B'])
    def test_tradeoff_requires_authorization(self):
        x=fixture(); set_value(x,1,'latency',1); self.assertIn('tradeoff_authorization_missing',compare(x)['blockers'])
    def test_authorized_tradeoff(self):
        x=fixture(); set_value(x,1,'latency',1); u=dict(id='U3',kind='confirmation',text='Choose A for lower cost despite latency.')
        x['baseline']['brief']['inputs'].append(u); refresh(x['baseline']); x['baseline']['nonrequirements'].append(dict(source_id='U3',reason='Choice authorization.')); x['baseline_sha256']=digest(x['baseline']); x['selection']['authorization']=[anchor(u)]
        self.assertEqual(compare(x)['status'],'review_ready_attestation')
    def test_unselected_unique_candidate(self):
        x=fixture(); x['selection']['alternative_id']=None; self.assertEqual(compare(x)['status'],'candidate_available')
    def test_dominated_selection(self):
        x=fixture(); x['selection']['alternative_id']='B'; self.assertIn('selection_not_on_frontier',compare(x)['blockers'])
    def test_all_fail(self):
        x=fixture(); set_value(x,0,'scope',False); set_value(x,1,'scope',False); self.assertIn('no_eligible_alternative',compare(x)['blockers'])
    def test_unknown_dimension(self):
        x=fixture(); x['alternatives'][0]['dimensions'][0]['status']='unknown'; self.assertIn('dimension:technical',compare(x)['alternatives'][0]['blockers'])
    def test_dimension_infeasible(self):
        x=fixture(); x['alternatives'][0]['dimensions'][0]['status']='infeasible'; self.assertEqual(compare(x)['alternatives'][0]['status'],'infeasible_attestation')
    def test_missing_dimension(self):
        x=fixture(); x['alternatives'][0]['dimensions'].pop()
        with self.assertRaises(ValueError): compare(x)
    def test_not_applicable_with_risk_rejected(self):
        x=fixture(); x['alternatives'][0]['risks']=[risk()]; d=x['alternatives'][0]['dimensions'][-2]; d.update(status='not_applicable',claim_ids=[])
        with self.assertRaises(ValueError): compare(x)
    def test_controlled_low_risk(self):
        x=fixture(); x['alternatives'][0]['risks']=[risk()]; self.assertEqual(compare(x)['status'],'review_ready_attestation')
    def test_high_residual_blocks(self):
        x=fixture(); x['alternatives'][0]['risks']=[risk(residual='high')]; self.assertIn('residual_risk:K1',compare(x)['alternatives'][0]['blockers'])
    def test_open_risk_cannot_lower(self):
        x=fixture(); x['alternatives'][0]['risks']=[risk(state='open')]
        with self.assertRaises(ValueError): compare(x)
    def test_open_low_risk_disclosed(self):
        x=fixture(); x['alternatives'][0]['risks']=[risk(state='open',inherent='low')]; x['alternatives'][1]['risks']=[risk(state='open',inherent='low')]; self.assertEqual(compare(x)['status'],'conditional_attestation')
    def test_riskier_candidate_cannot_dominate_clean(self):
        x=fixture(); x['alternatives'][0]['risks']=[risk(state='open',inherent='low')]; x['selection']['alternative_id']=None; self.assertEqual(compare(x)['frontier'],['A','B'])
    def test_risk_acceptance_needs_anchor(self):
        x=fixture(); x['alternatives'][0]['risks']=[risk(state='accepted',residual='high')]
        with self.assertRaises(ValueError): compare(x)
    def test_critical_even_if_accepted(self):
        x=fixture(); x['alternatives'][0]['risks']=[risk(state='accepted',residual='critical',authorization=[anchor(x['baseline']['brief']['inputs'][0])])]; self.assertIn('residual_risk:K1',compare(x)['alternatives'][0]['blockers'])
    def test_stale_evidence(self):
        x=fixture(); x['research']['sources'][0]['observed_on']='2025-01-01'; x['research_sha256']=digest(x['research']); self.assertIn('upstream_blocked',compare(x)['blockers'])
    def test_conflicting_evidence(self):
        x=fixture(); x['research']['sources'].append(source('S2','independent')); x['research']['claims'][0]['evidence'].append(ev('S2','contradicts')); x['research_sha256']=digest(x['research']); self.assertEqual(compare(x)['status'],'blocked')
    def test_frozen_baseline(self):
        x=fixture(); x['baseline']['requirements'][0]['statement']='Different.'
        with self.assertRaises(ValueError): compare(x)
    def test_frozen_research(self):
        x=fixture(); x['research']['claims'][0]['statement']='Different.'
        with self.assertRaises(ValueError): compare(x)
    def test_scope_mismatch(self):
        x=fixture(); x['research']['plan']['scope']='other'; x['research']['plan_sha256']=digest(x['research']['plan']); x['research_sha256']=digest(x['research'])
        with self.assertRaises(ValueError): compare(x)
    def test_blocking_baseline(self):
        x=fixture(); x['baseline']['ambiguities']=[ambiguity('blocking','unresolved')]; x['baseline_sha256']=digest(x['baseline']); self.assertIn('upstream_blocked',compare(x)['blockers'])
    def test_boolean_not_number(self):
        x=fixture(); set_value(x,0,'budget',True)
        with self.assertRaises(ValueError): compare(x)
    def test_unknown_extra_field(self):
        x=fixture(); x['made_up']=True
        with self.assertRaises(ValueError): compare(x)
    def test_feasibility_independent(self):
        x=fixture(); x['selection']['alternative_id']=None; y=s.feasibility(x,TODAY); self.assertEqual(y['status'],'assessed_attestation'); self.assertNotIn('frontier',y)
    def test_frozen_criteria(self):
        x=fixture(); x['criteria'][2]['limit']=99
        with self.assertRaisesRegex(ValueError, 'criteria changed'): compare(x)
    def test_research_decision_conflict(self):
        x=fixture(); x['research']['decisions']=[dict(id='D1', question_ids=['Q1'], requirement_ids=['R1'], selected='B', rationale='Original decision.', risks=[], validation='Verify.', alternatives=[dict(id=aid, label=aid, disposition='viable', rationale='Synthetic rationale.', claim_ids=['C1']) for aid in ('A','B')])]; x['research_sha256']=digest(x['research']); x['research_decision_id']='D1'
        self.assertIn('research_decision_conflict',compare(x)['blockers'])
    def test_high_accepted_risk_cannot_dominate_lower_risk(self):
        x=fixture(); u=dict(id='U3',kind='confirmation',text='I accept the high residual risk for A.')
        x['baseline']['brief']['inputs'].append(u); refresh(x['baseline']); x['baseline']['nonrequirements'].append(dict(source_id='U3',reason='Risk authorization.')); x['baseline_sha256']=digest(x['baseline'])
        x['alternatives'][0]['risks']=[risk(state='accepted',residual='high',authorization=[anchor(u)])]; x['alternatives'][1]['risks']=[risk(state='open',inherent='moderate',residual='moderate')]; x['selection']['alternative_id']=None
        self.assertEqual(compare(x)['frontier'],['A','B'])
    def test_cli_invalid(self):
        result=subprocess.run([sys.executable,str(SCRIPTS/'strategy.py'),'compare','-'],input='{}',text=True,capture_output=True,timeout=10); self.assertEqual(result.returncode,1)
    def test_cli_success(self):
        x=fixture(); x['research']['sources'][0]['observed_on']=dt.date.today().isoformat(); x['research_sha256']=digest(x['research']); result=subprocess.run([sys.executable,str(SCRIPTS/'strategy.py'),'compare','-'],input=json.dumps(x),text=True,capture_output=True,timeout=10); self.assertEqual(result.returncode,0,result.stderr); self.assertEqual(json.loads(result.stdout)['status'],'review_ready_attestation')


if __name__=='__main__': unittest.main()
