"""Synthetic Light scope regressions; no LLM or generated project is executed."""
import copy
import unittest
from test_audit import fixture, module


def light_fixture():
    p = fixture()
    p.update(selection_mode='Light', profile='Balanced')
    p['light_plan'] = dict(
        items=[dict(id='response', kind='feature', status='implement', origin='confirmed', requirements=['R1'], reason='Requested response', check='Assert schema'),
               dict(id='timeout', kind='control', status='implement', origin='necessary', requirements=['R1'], reason='Bound provider wait for response', check='Mock timeout'),
               dict(id='cache', kind='feature', status='defer', origin='optional', requirements=[], reason='No measured need')],
        choices=[dict(role='formatter', winner='tool-a', alternatives=['tool-b'], reason='Existing compatible convention', evidence='Inspected A and B', residual_check='Run format check')],
        design_envelope='Routes, cohesive services, client and typed response',
        downstream_scope_directive='Do not implement deferred items',
        downstream_simplicity_review='Remove unjustified layers before verification',
        prompt_reviewed=True)
    return p


class LightScopeTests(unittest.TestCase):
    def setUp(self): self.p = light_fixture()
    def check(self, expected): self.assertTrue(any(expected in x for x in module.audit(self.p, strict_light=True)), module.audit(self.p, strict_light=True))
    def test_valid(self): self.assertEqual(module.audit(self.p, strict_light=True), [])
    def test_missing_envelope(self): del self.p['light_plan']; self.check('Missing Light scope')
    def test_legacy_light(self): del self.p['light_plan']; self.assertEqual(module.audit(self.p), [])
    def test_full_unchanged(self): self.assertEqual(module.audit(fixture(), strict_light=True), [])
    def test_optional_expansion(self): self.p['light_plan']['items'][2].update(status='implement', check='test cache', requirements=['R1']); self.check('Optional expansion')
    def test_required_deferred(self): self.p['light_plan']['items'][0]['status']='defer'; self.check('defers required')
    def test_missing_confirmed(self): self.p['light_plan']['items'].pop(0); self.check('omits confirmed')
    def test_untraced_layer(self): self.p['light_plan']['items'].append(dict(id='extra-layer', kind='layer', status='implement', origin='necessary', requirements=[], reason='Pattern', check='exists')); self.check('not traced')
    def test_unknown_requirement(self): self.p['light_plan']['items'][1]['requirements']=['R999']; self.check('Unknown Light requirement')
    def test_missing_check(self): self.p['light_plan']['items'][1]['check']=''; self.check('Missing Light acceptance')
    def test_requested_cache(self):
        self.p['requirements'].append(dict(id='R2', origin='confirmed', instruction='Cache response', check='Second request hits cache'))
        self.p['light_plan']['items'][2].update(status='implement', origin='confirmed', requirements=['R2'], reason='Explicit request', check='Second request hits cache')
        self.assertEqual(module.audit(self.p, strict_light=True), [])
    def test_conflicting_tools(self): self.p['light_plan']['choices'].append(copy.deepcopy(self.p['light_plan']['choices'][0])); self.check('Conflicting Light approach')
    def test_missing_conflict_evidence(self): del self.p['light_plan']['choices'][0]['evidence']; self.check('Missing Light conflict evidence')
    def test_missing_downstream_directive(self): del self.p['light_plan']['downstream_scope_directive']; self.check('downstream_scope_directive')
    def test_missing_review(self): self.p['light_plan']['prompt_reviewed']=False; self.check('actual prompt review')

if __name__ == '__main__': unittest.main()
