"""Requirements ledger tests: declared inputs, not LLM semantic evaluation."""
import copy
import json
import subprocess
import sys
import unittest
from pathlib import Path

SCRIPTS = Path(__file__).resolve().parents[1] / 'skills/skill-prompt-architect/scripts'
sys.path.insert(0, str(SCRIPTS))
import requirements as r


def anchor(s):
    return dict(source_id=s['id'], start=0, end=len(s['text']), quote=s['text'])


def item(rid, kind, disposition, anchors=(), parents=(), acceptance=(), authorization=()):
    return dict(id=rid, statement=rid+' requirement', kind=kind, disposition=disposition,
                anchors=list(anchors), parents=list(parents), rationale='Declared rationale.',
                authorization=list(authorization), acceptance=list(acceptance))


def ledger():
    u1 = dict(id='U1', kind='request', text='Return local time.')
    u2 = dict(id='U2', kind='request', text='No database.')
    brief = dict(scope='fixture', inputs=[u1, u2])
    return dict(schema=1, brief=brief, brief_sha256=r.digest(brief),
                requirements=[item('R1','explicit','required',[anchor(u1)],acceptance=['Current time']),
                              item('R2','derived','required',parents=['R1'],acceptance=['Valid zone']),
                              item('R3','optional','deferred',parents=['R1']),
                              item('R4','exclusion','excluded',[anchor(u2)])],
                nonrequirements=[], ambiguities=[], conflicts=[])


def ambiguity(impact='reversible', kind='assumption'):
    return dict(id='A1',question='Which timezone?',requirement_ids=['R1'],impact=impact,
                options=[dict(id='O1',description='Capital'),dict(id='O2',description='Explicit zone')],
                resolution=dict(kind=kind,selected=None if kind=='unresolved' else 'O1',rationale='Bounded choice.',anchors=[]))


def refresh(x):
    x['brief_sha256']=r.digest(x['brief']); return x


def handoff(x=None):
    x=ledger() if x is None else x
    prompt='Return local time. Resolve timezone. Check current time. Check valid zone. No database.'
    return dict(schema=1, baseline=x, baseline_sha256=r.digest(x), mode='Light',prompt=prompt,prompt_sha256=r.digest(prompt),
                mappings=[dict(requirement_id='R1',instructions=['Return local time.'],acceptance=[dict(criterion='Current time',fragment='Check current time.')]),
                          dict(requirement_id='R2',instructions=['Resolve timezone.'],acceptance=[dict(criterion='Valid zone',fragment='Check valid zone.')])],
                exclusion_guards=[dict(requirement_id='R4',fragment='No database.')],disclosed_ambiguities=[])


class RequirementsTests(unittest.TestCase):
    def test_baseline(self):
        y=r.baseline(ledger()); self.assertEqual(y['status'],'review_ready_attestation'); self.assertEqual(y['active_ids'],['R1','R2']); self.assertEqual(y['deferred_ids'],['R3'])
    def test_tampered_brief(self):
        x=ledger(); x['brief']['inputs'][0]['text']='Changed.'
        with self.assertRaises(ValueError): r.baseline(x)
    def test_false_quote(self):
        x=ledger(); x['requirements'][0]['anchors'][0]['quote']='fake'
        with self.assertRaises(ValueError): r.baseline(x)
    def test_unicode_offsets(self):
        x=ledger(); u=x['brief']['inputs'][0]; u['text']='Hora de México 🇲🇽'; x['requirements'][0]['anchors']=[anchor(u)]
        self.assertEqual(r.baseline(refresh(x))['status'],'review_ready_attestation')
    def test_context_not_user(self):
        x=ledger(); x['brief']['inputs'][0]['kind']='context'
        with self.assertRaises(ValueError): r.baseline(refresh(x))
    def test_explicit_cannot_defer(self):
        x=ledger(); x['requirements'][0]['disposition']='deferred'
        with self.assertRaises(ValueError): r.baseline(x)
    def test_exclusion_cannot_activate(self):
        x=ledger(); x['requirements'][3]['disposition']='required'
        with self.assertRaises(ValueError): r.baseline(x)
    def test_orphan_derived(self):
        x=ledger(); x['requirements'][1]['parents']=[]
        with self.assertRaises(ValueError): r.baseline(x)
    def test_inactive_parent(self):
        x=ledger(); x['requirements'][1]['parents']=['R3']; x['requirements'][2]['parents']=['R1']
        self.assertEqual(r.baseline(x)['status'],'blocked')
    def test_cycle(self):
        x=ledger(); x['requirements'][1]['parents']=['R3']; x['requirements'][2]['parents']=['R2']
        with self.assertRaises(ValueError): r.baseline(x)
    def test_optional_without_authorization(self):
        x=ledger(); x['requirements'][2]['disposition']='approved'
        with self.assertRaises(ValueError): r.baseline(x)
    def test_optional_approved(self):
        x=ledger(); u=dict(id='U3',kind='confirmation',text='Include dashboard.'); x['brief']['inputs'].append(u)
        x['requirements'][2].update(disposition='approved',authorization=[anchor(u)],acceptance=['Dashboard loads'])
        self.assertIn('R3',r.baseline(refresh(x))['active_ids'])
    def test_missing_acceptance(self):
        x=ledger(); x['requirements'][0]['acceptance']=[]
        self.assertEqual(r.baseline(x)['status'],'blocked')
    def test_unclassified_input(self):
        x=ledger(); x['brief']['inputs'].append(dict(id='U3',kind='request',text='Also export.'))
        self.assertEqual(r.baseline(refresh(x))['findings'],[dict(code='unclassified_input',id='U3')])
    def test_background(self):
        x=ledger(); x['brief']['inputs'].append(dict(id='U3',kind='context',text='Background.')); x['nonrequirements']=[dict(source_id='U3',reason='Context only')]
        self.assertEqual(r.baseline(refresh(x))['status'],'review_ready_attestation')
    def test_blocking_ambiguity(self):
        x=ledger(); x['ambiguities']=[ambiguity('blocking','unresolved')]; self.assertEqual(r.baseline(x)['status'],'blocked')
    def test_blocking_assumption(self):
        x=ledger(); x['ambiguities']=[ambiguity('blocking')]; self.assertEqual(r.baseline(x)['status'],'blocked')
    def test_reversible_assumption(self):
        x=ledger(); x['ambiguities']=[ambiguity()]; self.assertEqual(r.baseline(x)['status'],'conditional_attestation')
    def test_confirmed_ambiguity(self):
        x=ledger(); u=dict(id='U3',kind='confirmation',text='Use capital.'); x['brief']['inputs'].append(u)
        a=ambiguity('blocking','user_confirmed'); a['resolution']['anchors']=[anchor(u)]; x['ambiguities']=[a]
        self.assertEqual(r.baseline(refresh(x))['status'],'review_ready_attestation')
    def test_unresolved_conflict(self):
        x=ledger(); x['conflicts']=[dict(id='C1',requirement_ids=['R1','R2'],description='Conflict.',resolution='unresolved',rationale='Needs review.',anchors=[])]
        self.assertEqual(r.baseline(x)['status'],'blocked')
    def test_handoff(self):
        self.assertEqual(r.handoff(handoff())['status'],'review_ready_attestation')
    def test_missing_mapping(self):
        x=handoff(); x['mappings'].pop(); self.assertEqual(r.handoff(x)['status'],'blocked')
    def test_missing_criterion(self):
        x=handoff(); x['mappings'][0]['acceptance']=[]; self.assertEqual(r.handoff(x)['status'],'blocked')
    def test_wrong_criterion(self):
        x=handoff(); x['mappings'][0]['acceptance'][0]['criterion']='Other'
        with self.assertRaises(ValueError): r.handoff(x)
    def test_fake_prompt_fragment(self):
        x=handoff(); x['mappings'][0]['instructions']=['Not present']
        with self.assertRaises(ValueError): r.handoff(x)
    def test_inactive_mapped(self):
        x=handoff(); x['mappings'].append(dict(requirement_id='R3',instructions=['Return local time.'],acceptance=[])); self.assertEqual(r.handoff(x)['status'],'blocked')
    def test_missing_exclusion(self):
        x=handoff(); x['exclusion_guards']=[]; self.assertEqual(r.handoff(x)['status'],'blocked')
    def test_missing_assumption_disclosure(self):
        b=ledger(); b['ambiguities']=[ambiguity()]; x=handoff(b); self.assertEqual(r.handoff(x)['status'],'blocked')
        x['prompt']+=' Assumption: capital.'; x['prompt_sha256']=r.digest(x['prompt']); x['disclosed_ambiguities']=[dict(ambiguity_id='A1',fragment='Assumption: capital.')]
        self.assertEqual(r.handoff(x)['status'],'conditional_attestation')
    def test_changed_baseline(self):
        x=handoff(); x['baseline']['requirements'][0]['rationale']='Changed.'
        with self.assertRaises(ValueError): r.handoff(x)
    def test_changed_prompt(self):
        x=handoff(); x['prompt']+=' Changed.'
        with self.assertRaises(ValueError): r.handoff(x)
    def test_auto_not_engine(self):
        x=handoff(); x['mode']='Auto'
        with self.assertRaises(ValueError): r.handoff(x)
    def test_cli_exit_and_privacy(self):
        x=ledger(); x['requirements'][0]['acceptance']=[]
        p=subprocess.run([sys.executable,str(SCRIPTS/'requirements.py'),'baseline','-'],input=json.dumps(x),text=True,capture_output=True,timeout=10)
        self.assertEqual(p.returncode,2); self.assertEqual(json.loads(p.stdout)['status'],'blocked'); self.assertNotIn('Return local time.',p.stdout)
    def test_duplicate_json_rejected(self):
        p=subprocess.run([sys.executable,str(SCRIPTS/'requirements.py'),'baseline','-'],input='{"schema":1,"schema":1}',text=True,capture_output=True,timeout=10)
        self.assertEqual(p.returncode,1)


if __name__=='__main__': unittest.main()
