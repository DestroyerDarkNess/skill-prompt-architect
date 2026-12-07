"""Executable regression checks with synthetic ledgers; not LLM evaluations."""
import importlib.util
from pathlib import Path
import unittest

path = Path(__file__).resolve().parents[1] / 'skills/skill-prompt-architect/scripts/audit_plan.py'
spec = importlib.util.spec_from_file_location('audit_plan', path)
module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(module)


def fixture():
    rows = [dict(id=k, required=True, selected=[], candidates=[], fallback='Explicit manual check') for k in sorted(module.GREENFIELD | {'security', 'integrations'})]
    acts = []
    names = []
    for key, name in [('architecture', 'architecture-patterns'), ('modularity', 'codebase-design')]:
        row = next(r for r in rows if r['id'] == key)
        row.update(selected=[name], output=f'{key} artifact', candidates=[dict(skill=name, status='selected', body_evidence='Design section: specific obligation')])
        row.pop('fallback')
        acts.append(dict(skill=name, step=1, activity_step=2, activity='design', directive=f'Load {name}', output=f'{key} artifact'))
        names.append(name)
    return dict(profile='Comprehensive', depth='lightweight', discovery='complete', task='greenfield', external_http=True, implementation_step=3, verified_skills=names, capabilities=rows, activations=acts, requirements=[dict(id='R1', origin='confirmed', instruction='Return typed response', check='Assert response schema')])


class AuditTests(unittest.TestCase):
    def setUp(self): self.p = fixture()
    def row(self, key): return next(r for r in self.p['capabilities'] if r['id'] == key)
    def fails(self, phrase): self.assertTrue(any(phrase in e for e in module.audit(self.p)), module.audit(self.p))
    def test_good(self): self.assertEqual(module.audit(self.p), [])
    def test_hybrid(self): self.p['profile'] = 'Balanced/Comprehensive'; self.fails('exactly one')
    def test_wrong_default(self): self.p['profile'] = 'Balanced'; self.fails('defaults to Comprehensive')
    def test_override(self):
        self.p.update(profile='Balanced', profile_override=True); self.assertEqual(module.audit(self.p), [])
    def test_missing_architecture(self): self.p['capabilities'].remove(self.row('architecture')); self.fails('Missing required capability: architecture')
    def test_missing_layout(self): self.p['capabilities'].remove(self.row('modularity')); self.fails('Missing required capability: modularity')
    def test_http_security(self): self.p['capabilities'].remove(self.row('security')); self.fails('Missing required capability: security')
    def test_omitted_candidate(self): self.row('modularity')['selected'] = []; self.fails('Candidate omitted')
    def test_partial_equivalence(self):
        row = self.row('architecture'); self.p['verified_skills'].append('other-design')
        row['candidates'].append(dict(skill='other-design', status='equivalent', retained='architecture-patterns', body_evidence='A', retained_body_evidence='B', obligation_mapping='partial', full_equivalence=False)); self.fails('Equivalence evidence incomplete')
    def test_full_equivalence_declared(self):
        self.p['verified_skills'].append('other-design'); self.row('architecture')['candidates'].append(dict(skill='other-design', status='equivalent', retained='architecture-patterns', body_evidence='A', retained_body_evidence='B', obligation_mapping='all declared obligations', full_equivalence=True)); self.assertEqual(module.audit(self.p), [])
    def test_missing_inspection(self): self.row('architecture')['candidates'][0]['status']='provisional'; self.fails('lacks inspection')
    def test_provisional(self): self.row('architecture')['candidates'][0].update(status='provisional', inspection_required=True); self.assertEqual(module.audit(self.p), [])
    def test_unverified(self): self.p['verified_skills'].remove('codebase-design'); self.fails('Unverified activation')
    def test_late_load(self): self.p['activations'][0]['step']=2; self.fails('not before activity')
    def test_late_design(self): self.p['activations'][0]['activity_step']=4; self.fails('Design activation too late')
    def test_summary_only(self): self.p['activations'].pop(); self.fails('Missing activation')
    def test_missing_contract_check(self): self.p['requirements'][0]['check']=''; self.fails('Untraceable requirement')
    def test_manual_fallback(self):
        row = self.row('architecture'); row.update(selected=[], candidates=[], fallback='Design boundaries and record rationale')
        self.p['activations'] = [a for a in self.p['activations'] if a['skill'] != 'architecture-patterns']
        self.p['verified_skills'].remove('architecture-patterns')
        self.assertEqual(module.audit(self.p), [])
    def test_missing_body_evidence(self):
        self.row('architecture')['candidates'][0].pop('body_evidence'); self.fails('lacks body evidence')
    def test_missing_design_artifact(self):
        self.row('modularity').pop('output'); self.fails('Missing design output')

class SelectionModeTests(unittest.TestCase):
    def setUp(self): self.p = fixture()
    def row(self, key): return next(r for r in self.p['capabilities'] if r['id'] == key)
    def fails(self, phrase): self.assertTrue(any(phrase in e for e in module.audit(self.p)), module.audit(self.p))
    def light(self): self.p.update(selection_mode='Light', profile='Balanced')
    def pragmatic(self):
        self.p['verified_skills'].append('alternate-design')
        candidate = dict(skill='alternate-design', status='pragmatic', retained=['architecture-patterns'], body_evidence='Section A: extra design review', retained_body_evidence='Section B: dependency boundaries', reason='Direct residual review avoids conflicting workflows', residual_action='Check imports against boundary diagram', residual_check='No inward dependency violation')
        self.row('architecture')['candidates'].append(candidate)
        return candidate
    def test_light_default(self): self.light(); self.assertEqual(module.audit(self.p), [])
    def test_full_default(self): self.p['selection_mode']='Full'; self.assertEqual(module.audit(self.p), [])
    def test_mode_hybrid(self): self.p['selection_mode']='Light/Full'; self.fails('exactly one selection mode')
    def test_light_wrong_profile(self): self.p['selection_mode']='Light'; self.fails('defaults to Balanced')
    def test_light_high_risk(self): self.p.update(selection_mode='Light', high_risk=True); self.assertEqual(module.audit(self.p), [])
    def test_light_pragmatic(self): self.light(); self.pragmatic(); self.assertEqual(module.audit(self.p), [])
    def test_full_rejects_pragmatic(self): self.pragmatic(); self.fails('only in Light')
    def test_light_requires_evidence(self): self.light(); self.pragmatic().pop('body_evidence'); self.fails('evidence/residual coverage incomplete')
    def test_light_requires_residual_check(self): self.light(); self.pragmatic().pop('residual_check'); self.fails('evidence/residual coverage incomplete')
    def test_light_no_false_equivalence(self): self.light(); self.pragmatic()['full_equivalence']=True; self.fails('cannot assert equivalence')
    def test_light_manual_pragmatic(self):
        self.light(); c=self.pragmatic(); c['retained']=[]; self.row('architecture')['fallback']='Check actual imports manually'; self.assertEqual(module.audit(self.p), [])
    def test_light_manual_missing_fallback(self): self.light(); self.pragmatic()['retained']=[]; self.fails('manual fallback missing')
    def test_light_preserves_architecture(self): self.light(); self.p['capabilities'].remove(self.row('architecture')); self.fails('Missing required capability: architecture')
    def test_light_preserves_security(self): self.light(); self.p['capabilities'].remove(self.row('security')); self.fails('Missing required capability: security')
    def test_light_preserves_activation(self): self.light(); self.p['activations'][0]['step']=2; self.fails('not before activity')

if __name__ == '__main__': unittest.main()
