# Interactive, user-scoped hook-only installation. PowerShell 5.1+.
[CmdletBinding()]
param(
    [ValidateSet('codex','claude-code','gemini-cli','opencode','opencode-v1','opencode-v2')]
    [string[]]$Harness,
    [string]$SkillRoot = (Join-Path $HOME '.agents\skills\skill-prompt-architect'),
    [switch]$Disabled
)
$ErrorActionPreference = 'Stop'
Write-Host "`nSkill Prompt Architect - optional automatic prompt hooks" -ForegroundColor Cyan
Write-Host 'This script registers hooks only. It never installs or updates the skill.'
if (-not $Harness) {
    Write-Host 'Select hooks only for agents where you completed the skill installation.'
    $choices = @{
        '1' = 'opencode-v1'
        '2' = 'opencode-v2'
        '3' = 'codex'
        '4' = 'claude-code'
        '5' = 'gemini-cli'
        '6' = 'opencode'
    }
    while ($true) {
        Write-Host '  1. OpenCode 1.x (CLI / Desktop)'
        Write-Host '  2. OpenCode 2.x (CLI / Desktop)'
        Write-Host '  3. Codex (CLI / Desktop)'
        Write-Host '  4. Claude Code'
        Write-Host '  5. Gemini CLI'
        Write-Host '  6. OpenCode (auto-detect CLI or reuse existing registration)'
        Write-Host '  0. Skip hooks / finish (existing hooks unchanged)'
        $answer = ([string](Read-Host 'Choose one or several numbers, separated by commas')).Trim()
        if ($answer -eq '0' -or $answer -eq '') {
            Write-Host 'Hook setup skipped. No hook was changed.'
            return
        }
        $numbers = @($answer -split '[,\s]+' | Where-Object { $_ -ne '' } | Select-Object -Unique)
        $invalid = @($numbers | Where-Object { -not $choices.ContainsKey($_) })
        if ($numbers.Count -eq 0 -or $invalid.Count -gt 0) {
            Write-Warning 'Enter valid menu numbers (or 0 to skip).'
            continue
        }
        $Harness = @($numbers | ForEach-Object { $choices[$_] })
        if (@($Harness | Where-Object { $_ -like 'opencode*' }).Count -gt 1) {
            Write-Warning 'Choose only one OpenCode option; the major versions are alternatives.'
            $Harness = $null
            continue
        }
        break
    }
    if (-not $Disabled) {
        $activation = ([string](Read-Host 'Enable selected hooks? [Y/n] (0 to cancel)')).Trim()
        if ($activation -eq '0') { Write-Host 'Hook setup cancelled. No hook was changed.'; return }
        while ($activation -notmatch '^(y|yes|n|no)?$') {
            $activation = ([string](Read-Host 'Enter Y, N, or 0 to cancel')).Trim()
            if ($activation -eq '0') { Write-Host 'Hook setup cancelled. No hook was changed.'; return }
        }
        if ($activation -match '^(n|no)$') { $Disabled = $true }
    }
}
$Harness = @($Harness | Select-Object -Unique)
if (@($Harness | Where-Object { $_ -like 'opencode*' }).Count -gt 1) { throw 'Choose only one OpenCode option.' }
# Check prerequisites before any hook changes.
$python = Get-Command python.exe, python, py.exe, py -CommandType Application -ErrorAction SilentlyContinue | Select-Object -First 1
if (-not $python) { throw 'Python 3.9+ is required for hooks. Install Python and run setup again.' }
$pythonPrefix = @()
if ($python.Name -match '^py(\.exe)?$') { $pythonPrefix = @('-3') }
& $python.Source @pythonPrefix -c 'import sys; sys.exit(0 if sys.version_info >= (3,9) else 1)'
if ($LASTEXITCODE -ne 0) { throw 'Python 3.9 or later is required for hooks. No hook was changed.' }
$installer = Join-Path $SkillRoot 'scripts\install_hook.py'
$skillFile = Join-Path $SkillRoot 'SKILL.md'
if (-not (Test-Path -LiteralPath $installer -PathType Leaf) -or -not (Test-Path -LiteralPath $skillFile -PathType Leaf)) {
    throw "Installed skill not found at $SkillRoot. Install the skill separately using your normal installation method, or pass -SkillRoot with its actual path. No hook was changed."
}
# Require the compatible hook installer (v5.5.2 fixed the OpenCode alias).
$version = Select-String -LiteralPath $skillFile -Pattern "^\s+version:\s*['`"]?([0-9]+\.[0-9]+\.[0-9]+)" | Select-Object -First 1
if (-not $version -or [version]($version.Matches[0].Groups[1].Value) -lt [version]'5.5.2') {
    throw 'The installed skill is older than v5.5.2 or its version is unknown. Update the skill separately first. No hook was changed.'
}
$verified = @()
$failed = @()
foreach ($selected in $Harness) {
    Write-Host "`nSetting up $selected ..." -ForegroundColor Cyan
    $hookArgs = @($installer, 'install', '--host', $selected)
    if (-not $Disabled) { $hookArgs += '--enable' }
    & $python.Source @pythonPrefix @hookArgs
    if ($LASTEXITCODE -ne 0) { $failed += $selected; Write-Warning "Hook installation failed for $selected. Existing conflicting registrations are not removed automatically."; continue }
    if ($Disabled) {
        & $python.Source @pythonPrefix $installer disable --host $selected
        if ($LASTEXITCODE -ne 0) { $failed += $selected; Write-Warning "Hook disable failed for $selected."; continue }
    }
    & $python.Source @pythonPrefix $installer doctor --host $selected
    if ($LASTEXITCODE -ne 0) { $failed += $selected; Write-Warning "Local verification failed for $selected."; continue }
    $verified += $selected
}
if ($verified.Count -gt 0) {
    $state = if ($Disabled) { 'registered and disabled' } else { 'registered and enabled' }
    Write-Host "`nHooks $state; local verification passed: $($verified -join ', ')" -ForegroundColor Green
    Write-Host 'Restart the selected hosts and approve hooks if required. Live host execution is not verified by this installer.'
}
if ($failed.Count -gt 0) { throw "Hook setup incomplete: $($failed -join ', '). Review the errors above. The skill installation is independent." }
