# Interactive, user-scoped skill + optional hook installation. PowerShell 5.1+.
[CmdletBinding()]
param(
    [ValidateSet('codex','claude-code','gemini-cli','opencode','opencode-v1','opencode-v2')]
    [string[]]$Harness,
    [string]$Source,
    [string]$SkillRoot = (Join-Path $HOME '.agents\skills\skill-prompt-architect'),
    [switch]$Disabled
)
$ErrorActionPreference = 'Stop'
$repo = 'DestroyerDarkNess/skill-prompt-architect'
if ([string]::IsNullOrWhiteSpace($Source)) {
    if ($PSScriptRoot -and (Test-Path -LiteralPath (Join-Path $PSScriptRoot 'skills\skill-prompt-architect\SKILL.md') -PathType Leaf)) {
        $Source = $PSScriptRoot
    } else {
        $Source = $repo
    }
}
# Prefer the native Windows shim; never change the execution policy.
$npx = Get-Command npx.cmd, npx -CommandType Application -ErrorAction SilentlyContinue | Select-Object -First 1
if (-not $npx) { throw 'Node.js/npm (npx) is required. Install it and reopen PowerShell.' }
Write-Host "`n[1/2] Install or update Skill Prompt Architect" -ForegroundColor Cyan
Write-Host 'Choose your agents in the native Skills CLI menu. Installation scope is global.'
# --yes belongs to npm/npx, not to the skills CLI. No -y or -a after the package name.
& $npx.Source --yes skills@latest add $Source --skill skill-prompt-architect -g
if ($LASTEXITCODE -ne 0) { throw 'Skill installation failed; no hook was changed.' }

Write-Host "`n[2/2] Optional automatic prompt hooks" -ForegroundColor Cyan
if (-not $Harness) {
    Write-Host 'Select hooks only for agents where you completed the skill installation.'
    Write-Host 'If the previous installation was cancelled, choose 0. No hooks will be changed.'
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
# A skill-only installation does not require Python. Check it before any hook changes.
$python = Get-Command python.exe, python, py.exe, py -CommandType Application -ErrorAction SilentlyContinue | Select-Object -First 1
if (-not $python) { throw 'Skill installation finished; Python 3.9+ is required only for the hooks. Install Python and run setup again.' }
$pythonPrefix = @()
if ($python.Name -match '^py(\.exe)?$') { $pythonPrefix = @('-3') }
& $python.Source @pythonPrefix -c 'import sys; sys.exit(0 if sys.version_info >= (3,9) else 1)'
if ($LASTEXITCODE -ne 0) { throw 'Python 3.9 or later is required for hooks. No hook was changed.' }
$installer = Join-Path $SkillRoot 'scripts\install_hook.py'
$skillFile = Join-Path $SkillRoot 'SKILL.md'
if (-not (Test-Path -LiteralPath $installer -PathType Leaf) -or -not (Test-Path -LiteralPath $skillFile -PathType Leaf)) {
    throw "Installed skill not found at $SkillRoot. Check the Skills CLI installation summary; use -SkillRoot with the actual global path. No hook was changed."
}
# Refuse to continue with a stale installation if the previous CLI step was cancelled or did not update it.
$version = Select-String -LiteralPath $skillFile -Pattern "^\s+version:\s*['`"]?([0-9]+\.[0-9]+\.[0-9]+)" | Select-Object -First 1
if (-not $version -or [version]($version.Matches[0].Groups[1].Value) -lt [version]'5.5.4') {
    throw 'The installed skill is older than v5.5.4 or its version is unknown. Complete the Skills CLI update first. No hook was changed.'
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
