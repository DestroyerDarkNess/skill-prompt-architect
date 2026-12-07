"""Static setup contract checks; native PowerShell/host execution is separate."""
from pathlib import Path
import re
import unittest

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = (ROOT / 'install.ps1').read_text(encoding='utf-8')
README = (ROOT / 'README.md').read_text(encoding='utf-8')
GUIDE = (ROOT / 'skills/skill-prompt-architect/hooks/install.md').read_text(encoding='utf-8')
HOSTS = {'codex', 'claude-code', 'gemini-cli', 'opencode', 'opencode-v1', 'opencode-v2'}
REMOTE = "& ([scriptblock]::Create((irm 'https://raw.githubusercontent.com/DestroyerDarkNess/skill-prompt-architect/main/install.ps1')))"


class OneStepInstallTests(unittest.TestCase):
    def test_optional_harness_and_remote_source(self):
        self.assertNotIn('[Parameter(Mandatory = $true)]', SCRIPT)
        match = re.search(r'\[ValidateSet\(([^)]+)\)\]', SCRIPT)
        self.assertEqual(set(re.findall(r"'([^']+)'", match.group(1))), HOSTS)
        self.assertIn('[string[]]$Harness', SCRIPT)
        self.assertIn("$repo = 'DestroyerDarkNess/skill-prompt-architect'", SCRIPT)
        self.assertIn('$Source = $repo', SCRIPT)
        self.assertIn('$Source = $PSScriptRoot', SCRIPT)

    def test_native_menu_not_suppressed(self):
        command = next(line for line in SCRIPT.splitlines() if line.startswith('& $npx.Source'))
        self.assertEqual(command, '& $npx.Source --yes skills@latest add $Source --skill skill-prompt-architect -g')
        # npm --yes precedes package name; Skills CLI gets no --yes/-y or --agent/-a.
        args = command.split('skills@latest', 1)[1].split()
        self.assertFalse({'-y', '--yes', '-a', '--agent', '--all'}.intersection(args))
        self.assertLess(SCRIPT.index(command), SCRIPT.index('Read-Host'))

    def test_absolute_installed_location_and_override(self):
        self.assertIn("Join-Path $HOME '.agents\\skills\\skill-prompt-architect'", SCRIPT)
        self.assertIn("Join-Path $SkillRoot 'scripts\\install_hook.py'", SCRIPT)
        self.assertIn('Test-Path -LiteralPath $installer -PathType Leaf', SCRIPT)
        self.assertNotRegex(SCRIPT, r'(?im)^\s*(cd|Set-Location)\b')

    def test_native_failures_checked_in_order(self):
        steps = ['& $npx.Source', '& $python.Source @pythonPrefix -c', '& $python.Source @pythonPrefix @hookArgs', '& $python.Source @pythonPrefix $installer doctor --host $selected']
        indices = [SCRIPT.index(step) for step in steps]
        self.assertEqual(indices, sorted(indices))
        for line, following in zip(SCRIPT.splitlines(), SCRIPT.splitlines()[1:]):
            if line.strip().startswith(('& $python.Source ', '& $npx.Source ')):
                self.assertIn('$LASTEXITCODE -ne 0', following)

    def test_menu_has_all_hosts_and_multi_select(self):
        choices = dict(re.findall(r"^\s+'([1-6])' = '([^']+)'", SCRIPT, re.M))
        self.assertEqual(set(choices.values()), HOSTS)
        self.assertEqual(len(choices), len(HOSTS))
        self.assertIn("$answer -split '[,\\s]+'", SCRIPT)
        self.assertIn('Select-Object -Unique', SCRIPT)
        self.assertIn('foreach ($selected in $Harness)', SCRIPT)
        self.assertIn('if (-not $Harness)', SCRIPT)

    def test_skip_before_python_or_hook_changes(self):
        skip = SCRIPT.index("if ($answer -eq '0' -or $answer -eq '')")
        self.assertLess(skip, SCRIPT.index('Get-Command python.exe'))
        self.assertIn('Hook setup skipped. No hook was changed.', SCRIPT)
        self.assertIn('existing hooks unchanged', SCRIPT)
        self.assertIn('If the previous installation was cancelled, choose 0', SCRIPT)
        self.assertIn("if ($activation -eq '0')", SCRIPT)

    def test_disabled_registration_is_verified(self):
        self.assertIn("if (-not $Disabled) { $hookArgs += '--enable' }", SCRIPT)
        self.assertIn("if ($activation -match '^(n|no)$') { $Disabled = $true }", SCRIPT)
        self.assertIn('& $python.Source @pythonPrefix $installer disable --host $selected', SCRIPT)
        self.assertIn('& $python.Source @pythonPrefix $installer doctor --host $selected', SCRIPT)
        self.assertIn('Enable selected hooks? [Y/n]', SCRIPT)

    def test_opencode_conflict_and_partial_failure(self):
        self.assertEqual(SCRIPT.count("$_ -like 'opencode*'"), 2)
        self.assertIn('Choose only one OpenCode option', SCRIPT)
        self.assertIn('$failed += $selected', SCRIPT)
        self.assertIn('if ($failed.Count -gt 0) { throw', SCRIPT)
        self.assertIn('Existing conflicting registrations are not removed automatically', SCRIPT)

    def test_no_implicit_uninstall_or_security_override(self):
        self.assertNotRegex(SCRIPT, r'(?i)Set-ExecutionPolicy|ExecutionPolicy\s+Bypass|Invoke-Expression|\brunAs\b|\buninstall\b|\bRemove-Item\b')
        self.assertIn('Live host execution is not verified', SCRIPT)

    def test_stale_version_guard_precedes_mutation(self):
        self.assertLess(SCRIPT.index('Select-String -LiteralPath $skillFile'), SCRIPT.index('foreach ($selected in $Harness)'))
        self.assertIn("-lt [version]'5.5.4'", SCRIPT)
        self.assertIn('No hook was changed', SCRIPT)

    def test_readme_one_remote_command_and_two_menus(self):
        section = README.split('### Install skill + hook in one step', 1)[1].split('| Host | Installed activation', 1)[0]
        self.assertEqual(section.count(REMOTE), 1)
        self.assertIn(REMOTE, GUIDE)
        self.assertIn('Two menus, one command', section)
        self.assertIn('No clone, no manual download, no directory changes', section)
        self.assertIn('Choose one or several numbers, separated by commas: 1,3', section)
        self.assertIn('Publish this release to `main`', section)
        self.assertIn('Review the source first', section)
        self.assertNotIn('npx --yes skills@latest add', section)

    def test_readme_documents_local_zip_and_conflict(self):
        self.assertIn('.\\install.ps1 -Harness codex', README)
        self.assertIn('**Never install both OpenCode majors**', README)
        self.assertIn('not a forced runtime refresh', README)
        self.assertIn('not** live host verification', README)
        self.assertIn('Python 3.9+ is required only if you choose hooks', README)


if __name__ == '__main__':
    unittest.main()
