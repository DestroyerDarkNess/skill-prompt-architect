"""Native operation boundaries and actual CLI / existing auditor integration."""
import json
from pathlib import Path
import subprocess
import sys
import unittest
from test_lifecycle import orchestration as life_orchestration
import operation as op
from research import digest

ROOT = Path(__file__).resolve().parents[1]
S = ROOT / 'skills/skill-prompt-architect'


def request(**kwargs):
    return dict(dict(schema=1, scope='fixture', operation=None, intent='task', action='execute', approval='not_required'), **kwargs)


def preflight(r=None, orch=None):
    spec = orch['prompt'] if orch else 'Keep existing API contract; run regression tests.'
    return dict(schema=1, request=r or request(), working_spec=spec,
                criteria=[dict(id='c1', statement='Verify acceptance criterion.')],
                review=dict(status='pass', spec_sha256=digest(spec), summary='Synthetic host review'), orchestration=orch)


def receipt(p=None, action='execute', checks=None):
    p = p or preflight()
    return dict(schema=1, preflight=p, preflight_sha256=digest(p), performed_action=action,
                checks=[dict(id='c1', status='pass', evidence='Synthetic evidence')] if checks is None else checks,
                summary='Synthetic result')


class NativeOperation(unittest.TestCase):
    def test_default(self):
        self.assertEqual(op.resolve(request())['operation'], 'Direct')
        self.assertEqual(op.resolve(request())['effective_action'], 'execute')

    def test_read_only(self):
        self.assertEqual(op.resolve(request(action='inspect'))['effective_action'], 'inspect')

    def test_plan(self):
        self.assertEqual(op.resolve(request(action='plan'))['effective_action'], 'plan')

    def test_pending_approval(self):
        self.assertEqual(op.resolve(request(approval='pending'))['effective_action'], 'plan')

    def test_granted_approval(self):
        self.assertEqual(op.resolve(request(approval='granted'))['effective_action'], 'execute')

    def test_prompt(self):
        r = op.resolve(request(intent='prompt', action='none'))
        self.assertEqual((r['operation'], r['effective_action']), ('Prompt', 'none'))

    def test_standalone(self):
        self.assertEqual(op.resolve(request(intent='standalone', action='none'))['operation'], 'Standalone')

    def test_conflicting_explicit_mode(self):
        for r in (request(operation='Prompt'), request(operation='Direct', intent='prompt', action='none'), request(intent='prompt')):
            self.assertEqual(op.resolve(r)['status'], 'clarification_required')
            self.assertEqual(op.resolve(r)['effective_action'], 'none')

    def test_bare_invocation(self):
        self.assertEqual(op.resolve(request(intent='unclear', action='none'))['status'], 'clarification_required')

    def test_no_action(self):
        self.assertEqual(op.resolve(request(action='none'))['status'], 'clarification_required')

    def test_unknown_fields_and_bool_schema(self):
        for r in (request(schema=True), request(extra=True), request(operation='Auto')):
            with self.assertRaises(ValueError): op.resolve(r)

    def test_ready_without_optional_orchestration(self):
        p = op.preflight(preflight())
        self.assertEqual(p['status'], 'ready_attestation')
        self.assertIsNone(p['orchestration_status'])

    def test_prompt_not_execution_ready(self):
        self.assertEqual(op.preflight(preflight(request(intent='prompt', action='none')))['status'], 'blocked')

    def test_missing_or_failed_review(self):
        for status in (None, 'fail', 'unavailable'):
            p = preflight()
            if status is None: p['review'] = None
            else: p['review']['status'] = status
            self.assertEqual(op.preflight(p)['status'], 'blocked')

    def test_stale_spec(self):
        p = preflight(); p['working_spec'] += ' Changed.'
        self.assertRaises(ValueError, op.preflight, p)

    def test_empty_duplicate_criteria(self):
        for kind in ('empty', 'duplicate'):
            p = preflight(); p['criteria'] = [] if kind == 'empty' else p['criteria'] * 2
            self.assertRaises(ValueError, op.preflight, p)

    def test_real_orchestration_both_engines(self):
        for mode in ('Light', 'Full'):
            p = preflight(orch=life_orchestration(mode=mode))
            self.assertEqual(op.preflight(p)['orchestration_status'], 'review_ready_attestation')

    def test_blocked_orchestration(self):
        d = life_orchestration(); del d['ledgers']['lifecycle']
        self.assertEqual(op.preflight(preflight(orch=d))['status'], 'blocked')

    def test_wrong_orchestration_scope(self):
        self.assertRaises(ValueError, op.preflight, preflight(request(scope='different'), life_orchestration()))

    def test_wrong_orchestration_text(self):
        p = preflight(orch=life_orchestration()); p['working_spec'] += ' new'; p['review']['spec_sha256'] = digest(p['working_spec'])
        self.assertRaises(ValueError, op.preflight, p)

    def test_completed_action(self):
        self.assertEqual(op.outcome(receipt())['status'], 'declared_action_completed')

    def test_unauthorized_action(self):
        for r in (request(action='inspect'), request(action='plan'), request(approval='pending')):
            self.assertIn('action_exceeds_boundary', op.outcome(receipt(preflight(r)))['blockers'])

    def test_plan_only(self):
        result = op.outcome(receipt(preflight(request(approval='pending')), action='plan'))
        self.assertEqual(result['status'], 'declared_action_completed')
        self.assertEqual(result['effective_action'], 'plan')
        self.assertTrue(result['approval_pending'])

    def test_partial_work(self):
        self.assertEqual(op.outcome(receipt(action='inspect'))['status'], 'incomplete')
        self.assertEqual(op.outcome(receipt(checks=[]))['unsatisfied_criteria'], ['c1'])

    def test_failed_and_unavailable_checks(self):
        for status, evidence in [('fail','failed check'), ('unavailable',None), ('not_run',None)]:
            self.assertEqual(op.outcome(receipt(checks=[dict(id='c1',status=status,evidence=evidence)]))['status'], 'incomplete')

    def test_invalid_check_evidence(self):
        for status, evidence in [('pass',None), ('not_run','fake'), ('fail','')]:
            self.assertRaises(ValueError, op.outcome, receipt(checks=[dict(id='c1',status=status,evidence=evidence)]))

    def test_unknown_or_duplicate_check(self):
        for ids in (['wrong'], ['c1','c1']):
            self.assertRaises(ValueError, op.outcome, receipt(checks=[dict(id=i,status='pass',evidence='fixture') for i in ids]))

    def test_stale_preflight(self):
        d = receipt(); d['preflight']['criteria'][0]['statement'] = 'Changed.'
        self.assertRaises(ValueError, op.outcome, d)

    def test_blocked_preflight_not_completed(self):
        p = preflight(); p['review'] = None
        self.assertEqual(op.outcome(receipt(p))['status'], 'blocked')

    def test_cli(self):
        for cmd, data, status in [('resolve', request(),0), ('preflight',preflight(),0), ('outcome',receipt(),0), ('outcome',receipt(checks=[]),2), ('resolve',request(intent='unclear'),2), ('resolve',request(schema=7),1)]:
            p = subprocess.run([sys.executable, str(S/'scripts/operation.py'),cmd,'-'],input=json.dumps(data), text=True,capture_output=True,timeout=15)
            self.assertEqual(p.returncode,status,p.stderr)

    def test_native_contract_precedes_engine(self):
        t = (S/'SKILL.md').read_text(encoding='utf-8')
        self.assertLess(t.index('operation/workflow.md'), t.index('## 1. Dispatch'))
        self.assertIn('Direct is the default operation', t)
        for name in ('profiles/light-v2.1/workflow.md','full-workflow.md'):
            self.assertIn(name,t)
        self.assertIn('apply the native contract to steps 5–7',t)

    def test_direct_specialist_selection_is_linked_at_entry(self):
        dispatcher = (S / 'SKILL.md').read_text(encoding='utf-8')
        entry = dispatcher.split('## v5.0 Intelligent Orchestration', 1)[0]
        self.assertIn('](operation/workflow.md#discover-and-select-specialists-in-direct)', entry)
        workflow = (S / 'operation/workflow.md').read_text(encoding='utf-8')
        self.assertIn('## Discover and select specialists in Direct', workflow)

    def test_specialist_coverage_is_shared_before_both_engines(self):
        dispatcher = (S / 'SKILL.md').read_text(encoding='utf-8')
        entry = dispatcher.split('## 1. Dispatch', 1)[0]
        self.assertIn('](references/specialist-coverage.md)', entry)
        workflow = (S / 'operation/workflow.md').read_text(encoding='utf-8')
        self.assertIn('](../references/specialist-coverage.md)', workflow)
        self.assertTrue((S / 'references/specialist-coverage.md').is_file())

    def test_direct_ui_links_early_reference_lookup_before_engine_dispatch(self):
        dispatcher = (S / 'SKILL.md').read_text(encoding='utf-8')
        entry = dispatcher.split('## 1. Dispatch', 1)[0]
        self.assertIn('](ui-references/workflow.md#start-with-the-catalog)', entry)
        workflow = (S / 'ui-references/workflow.md').read_text(encoding='utf-8')
        self.assertIn('## Start with the catalog', workflow)

    def test_shared_ui_contract_reaches_direct_preflight(self):
        target = 'ui-references/workflow.md#ui-design-preflight'
        dispatcher = (S / 'SKILL.md').read_text(encoding='utf-8')
        self.assertIn(target, dispatcher.split('## 1. Dispatch', 1)[0])
        operation = (S / 'operation/workflow.md').read_text(encoding='utf-8')
        preflight = operation.split('3. Apply steps 5–6', 1)[1].split('\n4. Perform', 1)[0]
        self.assertIn('../' + target, preflight)
        workflow = (S / 'ui-references/workflow.md').read_text(encoding='utf-8')
        self.assertIn('## UI design preflight', workflow)

    def test_no_legacy_integration_artifacts(self):
        for p in ('hooks','scripts/prompt_hook.py','scripts/install_hook.py','scripts/compiler_bridge.py'):
            self.assertFalse((S/p).exists())
        self.assertFalse((ROOT/'install.ps1').exists())


if __name__ == '__main__': unittest.main()
