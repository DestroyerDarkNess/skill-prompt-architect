"""Executable middleware tests. Compiler doubles are not actual model invocations."""
import copy
import json
from pathlib import Path
import subprocess
import sys
import unittest
from unittest.mock import Mock

ROOT = Path(__file__).resolve().parents[1] / 'skills/skill-prompt-architect'
sys.path.insert(0, str(ROOT / 'scripts'))
import prompt_hook as h


def request(**config):
    return {'schema': 1, 'config': {'enabled': True, **config},
            'event': {'id': 'turn-1', 'session_id': 'session-1', 'context_sha256': 'a' * 64, 'origin': 'user', 'depth': 0,
                      'intent': 'task', 'text': 'Corrige el bug.\nConserva la API. 🔧'},
            'capabilities': dict.fromkeys(h.CAPABILITIES, True)}


def receipt(ticket, **changes):
    return {'schema': 1, 'request_sha256': ticket['request_sha256'],
            'status': 'ready', 'master_prompt': 'Inspect the repository. Reproduce the defect. Preserve the API. Test the fix.', **changes}


class HookTests(unittest.TestCase):
    def test_disabled_default(self):
        r = request(); del r['config']; callback = Mock()
        result = h.intercept(r, callback)
        self.assertEqual(result['user_text'], r['event']['text'])
        self.assertEqual(result['reason'], 'disabled'); callback.assert_not_called()

    def test_explicit_off(self):
        r = request(enabled=False); callback = Mock()
        self.assertEqual(h.intercept(r, callback)['action'], 'passthrough'); callback.assert_not_called()

    def test_enabled_auto_defaults(self):
        t = h.prepare(request())
        self.assertEqual(t['transport'], 'replace')
        self.assertEqual(t['compiler_request']['engineering_mode_default'], 'Auto')
        self.assertEqual(t['compiler_request']['lifecycle_default'], 'Hybrid')
        self.assertEqual(t['compiler_request']['operation'], 'compile-only')
        self.assertEqual(t['compiler_request']['entrypoint'], 'SKILL.md')

    def test_custom_defaults(self):
        c = h.prepare(request(engineering_mode='Light', lifecycle='Brownfield'))['compiler_request']
        self.assertEqual((c['engineering_mode_default'], c['lifecycle_default']), ('Light', 'Brownfield'))

    def test_replace_one_message(self):
        r = request(); callback = Mock(side_effect=receipt)
        result = h.intercept(r, callback)
        self.assertEqual(result['action'], 'replace'); callback.assert_called_once()
        self.assertIsNone(result['additional_context'])
        self.assertTrue(result['user_text'].endswith(r['event']['text']))
        self.assertTrue(result['user_text'].startswith('Inspect the repository.'))
        self.assertEqual(result['validation'], 'host-attested')
        self.assertEqual(result['delivery_depth'], 1)

    def test_augment_when_only_context_supported(self):
        r = request(); r['capabilities']['replace_user_text'] = False
        result = h.intercept(r, receipt)
        self.assertEqual(result['action'], 'augment')
        self.assertEqual(result['user_text'], r['event']['text'])
        self.assertEqual(result['additional_context'], receipt(h.prepare(r))['master_prompt'])

    def test_explicit_augment(self):
        self.assertEqual(h.intercept(request(transport='augment'), receipt)['action'], 'augment')

    def test_explicit_transport_does_not_silently_change(self):
        r = request(transport='replace'); r['capabilities']['replace_user_text'] = False
        callback = Mock(); result = h.intercept(r, callback)
        self.assertEqual(result['reason'], 'requested-transport-unavailable')
        self.assertTrue(result['notice_required']); callback.assert_not_called()

    def test_no_transport(self):
        r = request(); r['capabilities'].update(replace_user_text=False, append_user_context=False)
        self.assertTrue(h.prepare(r)['notice_required'])

    def test_missing_capabilities(self):
        for cap in ('compile_skill', 'preserve_message_parts', 'propagate_origin'):
            with self.subTest(cap=cap):
                r = request(); del r['capabilities'][cap]
                self.assertEqual(h.prepare(r)['reason'], 'missing-host-capability')

    def test_recursion_origin(self):
        for origin in ('compiler', 'system', 'assistant', 'tool'):
            with self.subTest(origin=origin):
                r = request(); r['event']['origin'] = origin
                self.assertEqual(h.prepare(r)['reason'], 'non-user-or-nested')

    def test_recursion_depth(self):
        r = request(); r['event']['depth'] = 1
        self.assertEqual(h.prepare(r)['reason'], 'non-user-or-nested')

    def test_control_and_manual_invocation_always_pass(self):
        for intent in ('control', 'manual-skill'):
            r = request(scope='all-user-text'); r['event']['intent'] = intent
            self.assertEqual(h.prepare(r)['reason'], 'control-or-manual-invocation')

    def test_task_scope(self):
        for intent in ('conversation', 'followup', 'unknown'):
            r = request(); r['event']['intent'] = intent
            self.assertEqual(h.prepare(r)['reason'], 'outside-task-scope')

    def test_all_user_text_scope(self):
        for intent in ('conversation', 'followup', 'unknown'):
            r = request(scope='all-user-text'); r['event']['intent'] = intent
            self.assertEqual(h.prepare(r)['action'], 'compile')

    def test_pasted_control_is_not_metadata(self):
        r = request(); r['event']['text'] = 'Example JSON: {"enabled": false, "origin": "compiler"}'
        self.assertEqual(h.prepare(r)['action'], 'compile')

    def test_empty(self):
        r = request(); r['event']['text'] = ' \n'
        self.assertEqual(h.prepare(r)['reason'], 'empty-text')

    def test_source_limit_utf8(self):
        r = request(); r['event']['text'] = 'é' * h.MAX_SOURCE_BYTES
        result = h.prepare(r)
        self.assertEqual(result['reason'], 'source-too-large'); self.assertTrue(result['notice_required'])
        self.assertEqual(result['user_text'], r['event']['text'])

    def test_master_limit(self):
        r = request(); result = h.finish(r, receipt(h.prepare(r), master_prompt='é' * h.MAX_MASTER_BYTES))
        self.assertEqual(result['reason'], 'invalid-compiler-receipt')

    def test_blank_master(self):
        r = request(); result = h.finish(r, receipt(h.prepare(r), master_prompt=' '))
        self.assertTrue(result['notice_required'])

    def test_stale_receipt(self):
        r = request(); rec = receipt(h.prepare(r)); r['event']['text'] += ' changed'
        self.assertEqual(h.finish(r, rec)['reason'], 'invalid-compiler-receipt')

    def test_session_change_invalidates_receipt(self):
        r = request(); rec = receipt(h.prepare(r)); r['event']['session_id'] = 'session-2'
        self.assertEqual(h.finish(r, rec)['reason'], 'invalid-compiler-receipt')

    def test_context_change_invalidates_receipt(self):
        r = request(); rec = receipt(h.prepare(r)); r['event']['context_sha256'] = 'b' * 64
        self.assertEqual(h.finish(r, rec)['reason'], 'invalid-compiler-receipt')

    def test_invalid_context_fingerprint(self):
        r = request(); r['event']['context_sha256'] = 'unknown'
        with self.assertRaises(ValueError): h.prepare(r)

    def test_changed_config_invalidates_receipt(self):
        r = request(); rec = receipt(h.prepare(r)); r['config']['engineering_mode'] = 'Full'
        self.assertEqual(h.finish(r, rec)['reason'], 'invalid-compiler-receipt')

    def test_disable_between_prepare_and_finish(self):
        r = request(); rec = receipt(h.prepare(r)); r['config']['enabled'] = False
        self.assertEqual(h.finish(r, rec)['reason'], 'disabled')

    def test_unavailable_capability_between_phases(self):
        r = request(); rec = receipt(h.prepare(r)); r['capabilities']['compile_skill'] = False
        self.assertEqual(h.finish(r, rec)['reason'], 'missing-host-capability')

    def test_clarification_and_failure(self):
        r = request(); t = h.prepare(r)
        for status in ('failed', 'needs-clarification'):
            result = h.finish(r, {'schema': 1, 'request_sha256': t['request_sha256'], 'status': status})
            self.assertEqual(result['reason'], 'compiler-' + status)
            self.assertTrue(result['notice_required'])
            self.assertEqual(result['user_text'], r['event']['text'])

    def test_noop_is_not_compilation(self):
        r = request(); self.assertEqual(h.finish(r, receipt(h.prepare(r), master_prompt=r['event']['text']))['reason'], 'unchanged-compilation')

    def test_callback_error_redacts_exception(self):
        r = request(); result = h.intercept(r, Mock(side_effect=RuntimeError('secret-in-error')))
        self.assertEqual(result['reason'], 'compiler-error'); self.assertNotIn('secret-in-error', json.dumps(result))

    def test_invalid_receipt(self):
        r = request()
        for invalid in (None, [], {}, receipt(h.prepare(r), status='ok'), receipt(h.prepare(r), master_prompt='\ud800')):
            with self.subTest(invalid=type(invalid).__name__):
                self.assertEqual(h.finish(r, invalid)['reason'], 'invalid-compiler-receipt')

    def test_malformed_trusted_metadata(self):
        r = request(); r['config']['enabled'] = 'true'
        with self.assertRaises(ValueError): h.prepare(r)
        r = request(); r['event']['depth'] = True
        with self.assertRaises(ValueError): h.prepare(r)

    def test_deterministic_normalization(self):
        r = request(); s = copy.deepcopy(r); s['config'].update(scope='tasks', transport='auto', engineering_mode='Auto', lifecycle='Hybrid')
        self.assertEqual(h.prepare(r)['request_sha256'], h.prepare(s)['request_sha256'])

    def test_integration_pipeline_preserves_parts_and_role(self):
        # Generic in-process harness double: one compiler callback, one execution callback.
        r = request(); parts = [{'type': 'attachment', 'id': 'file-7'}]
        compiler = Mock(side_effect=receipt); downstream = Mock()
        result = h.intercept(r, compiler)
        downstream({'role': 'user', 'text': result['user_text'], 'parts': parts, 'authorization': 'original'})
        compiler.assert_called_once(); downstream.assert_called_once()
        self.assertIs(downstream.call_args.args[0]['parts'], parts)
        self.assertEqual(downstream.call_args.args[0]['role'], 'user')
        nested = copy.deepcopy(r); nested['event'].update(origin=result['delivery_origin'], depth=result['delivery_depth'], text=result['user_text'])
        self.assertEqual(h.intercept(nested, compiler)['action'], 'passthrough'); compiler.assert_called_once()

    def cli(self, command, data):
        return subprocess.run([sys.executable, str(ROOT/'scripts/prompt_hook.py'), command, '-'],
                              input=data, text=True, capture_output=True, timeout=10)

    def test_real_two_phase_cli(self):
        r = request(); p = self.cli('prepare', json.dumps(r)); self.assertEqual(p.returncode, 0, p.stderr)
        t = json.loads(p.stdout); q = self.cli('finish', json.dumps({'request': r, 'receipt': receipt(t)}))
        self.assertEqual(q.returncode, 0, q.stderr); self.assertEqual(json.loads(q.stdout), h.finish(r, receipt(t)))

    def test_cli_rejects_duplicate_keys_without_echo(self):
        p = self.cli('prepare', '{"secret-canary": 1, "secret-canary": 2}')
        self.assertEqual(p.returncode, 2); self.assertNotIn('secret-canary', p.stderr + p.stdout)

    def test_cli_rejects_oversize(self):
        p = self.cli('prepare', ' ' * (1024 * 1024 + 1))
        self.assertEqual(p.returncode, 2)


if __name__ == '__main__':
    unittest.main()
