"""Static instruction regressions. These do not simulate an LLM or discover real hosts."""
import re
from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parents[1] / 'skills/skill-prompt-architect'
LIGHT = ROOT / 'profiles/light-v2.1'
SHARED = ROOT / 'references/host-discovery.md'
# Explicitly isolated, optional experiment and hook integrations only. No host names or
# host-specific paths/commands should appear in active generation instructions.
OPTIONAL = {'behavior/adapters/opencode.py', 'behavior/cli.md', 'behavior/workflow.md',
            'hooks/install.md', 'scripts/install_hook.py', 'hooks/integrations/host_hook.py'}
HOST_SPECIFIC = re.compile(r'\b(?:open\s*code|codex|claude(?:[ -]code)?|cursor)\b|\.(?:opencode|claude|cursor|codex)(?:[/\\]|\b)', re.I)


class HostDiscoveryTests(unittest.TestCase):
    def test_no_brand_specific_core(self):
        for p in ROOT.rglob('*'):
            if p.suffix not in {'.md', '.py'} or p.relative_to(ROOT).as_posix() in OPTIONAL:
                continue
            with self.subTest(path=p.relative_to(ROOT)):
                self.assertIsNone(HOST_SPECIFIC.search(p.read_text(encoding='utf-8')))

    def test_no_hardcoded_inventory_command(self):
        pattern = re.compile(r'\bnpx\s+skills(?:@\S+)?\s+list\b|\bDefault CLI target\b', re.I)
        for p in ROOT.rglob('*.md'):
            with self.subTest(path=p.relative_to(ROOT)):
                self.assertIsNone(pattern.search(p.read_text(encoding='utf-8')))

    def test_both_engine_references_resolve_same_policy(self):
        for base, workflow in [(ROOT, ROOT/'full-workflow.md'), (LIGHT, LIGHT/'workflow.md')]:
            with self.subTest(workflow=workflow):
                text = workflow.read_text(encoding='utf-8')
                self.assertIn('[skill-discovery.md](references/skill-discovery.md)', text)
                self.assertIn('Use the shared host-neutral discovery policy linked there before any inventory operation', text)
                ref = base/'references/skill-discovery.md'
                m = re.search(r'\[host-neutral discovery policy\]\(([^)]+)\)', ref.read_text(encoding='utf-8'))
                self.assertIsNotNone(m)
                self.assertEqual((ref.parent/m.group(1)).resolve(), SHARED.resolve())

    def test_mandatory_policy_not_only_behavioral(self):
        text = (ROOT/'SKILL.md').read_text(encoding='utf-8')
        self.assertIn('Mandatory portability invariant', text)
        self.assertIn('[host-neutral discovery](references/host-discovery.md)', text)
        self.assertLess(text.index('Mandatory portability invariant'), text.index('## v5.0 Intelligent Orchestration'))
        self.assertIn('This applies to every mode', text)
        self.assertIn('never require a host-specific adapter', text)

    def test_unknown_target_native_and_remote_rules(self):
        t = SHARED.read_text(encoding='utf-8')
        for phrase in ('No default harness', 'current host\'s exposed capabilities only for the current task', 'require the executor to discover its own effective inventory', 'A current-host inventory is not transferable evidence', 'mark discovery incomplete and delegate discovery to that target', 'native catalog reporting a skill as available is sufficient even without shell access'):
            self.assertIn(phrase, t)

    def test_inventory_failure_is_not_absence(self):
        t = SHARED.read_text(encoding='utf-8')
        self.assertIn('verified absence (only from a complete authoritative inventory)', t)
        self.assertIn('failed command', t)
        self.assertIn('not proof of absence', t)
        self.assertIn('preserve the error', t)
        self.assertIn('never invent invocation syntax', t)

    def test_no_bootstrap_or_guessed_cli(self):
        t = SHARED.read_text(encoding='utf-8')
        for phrase in ('actual executable, syntax, target identifier (if required), scope and authorization are established', 'Never guess flags or substitute another harness', 'Do not download, update, install, execute package-manager bootstrap commands', 'Inspect only roots reported by the confirmed target catalog', 'Do not require Python, Node.js, a terminal, an adapter'):
            self.assertIn(phrase, t)

    def test_hook_installer_is_explicit_only(self):
        dispatcher = (ROOT / 'SKILL.md').read_text(encoding='utf-8')
        self.assertIn('Never register hooks or change host configuration automatically', dispatcher)
        self.assertIn('not a separate pre-LLM compilation', dispatcher)
        for file in (ROOT / 'scripts').glob('*.py'):
            if file.name == 'install_hook.py':
                continue
            self.assertNotRegex(file.read_text(encoding='utf-8'), r'(?m)^\s*(?:import install_hook|from install_hook import)')

    def test_optional_adapter_is_not_default(self):
        cli = (ROOT/'behavior/cli.md').read_text(encoding='utf-8')
        main, example = cli.split('## Optional OpenCode example (not required)', 1)
        self.assertIsNone(HOST_SPECIFIC.search(main))
        self.assertIn('For this optional example only', example)
        self.assertIn('No host-specific adapter is required', main)
        self.assertIn('"script": "trusted-host-adapter.py"', main)


if __name__ == '__main__':
    unittest.main()
