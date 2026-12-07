"""Offline structural smoke test. No LLM, package install, or network needed."""
from pathlib import Path
import re
import hashlib
import json

ROOT = Path(__file__).resolve().parents[1]
SKILL = ROOT / 'skills' / 'skill-prompt-architect'

def check(condition, message):
    if not condition:
        raise SystemExit(f'FAIL: {message}')

dispatcher = (SKILL / 'SKILL.md').read_text(encoding='utf-8')
text = dispatcher
full = (SKILL / 'full-workflow.md').read_text(encoding='utf-8')
check(text.startswith('---\n'), 'frontmatter opening')
parts = text.split('---\n', 2)
check(len(parts) == 3, 'frontmatter closing')
front = parts[1]
match = re.search(r'^name: ([a-z0-9-]+)$', front, re.M)
check(match and match.group(1) == SKILL.name and len(match.group(1)) <= 64, 'skill name')
match = re.search(r'^description: >-\n((?:  .+\n)+)', front, re.M)
check(match and 0 < len(' '.join(line.strip() for line in match.group(1).splitlines())) <= 1024, 'description length')
paths = re.findall(r'\]\(((?:references|assets|evolution)/[^)]+)\)', full)
check(len(set(paths)) == 13, 'reference index coverage')
check("version: '3.3.0'" in front, 'version metadata')
for path in paths:
    check((SKILL / path).is_file(), f'missing reference {path}')
techniques = (SKILL / 'references/techniques.md').read_text(encoding='utf-8')
expected = ['Zero-shot', 'Few-shot', 'Chain-of-Thought (CoT)', 'Meta Prompting', 'Self-Consistency', 'Generate Knowledge Prompting', 'Prompt Chaining', 'Tree of Thoughts (ToT)', 'Retrieval Augmented Generation (RAG)', 'Automatic Reasoning and Tool-use (ART)', 'Automatic Prompt Engineer (APE)', 'Active-Prompt', 'Directional Stimulus Prompting', 'Program-Aided Language Models (PAL)', 'ReAct', 'Reflexion', 'Multimodal CoT', 'Graph Prompting']
for name in expected:
    check(f'| {name} |' in techniques, f'missing technique {name}')
for file in [ROOT / 'README.md', ROOT / 'tests/scenarios.md', SKILL / 'references/skill-discovery.md']:
    check(file.is_file(), f'missing file {file.name}')
readme = (ROOT / 'README.md').read_text(encoding='utf-8')
check('npx skills@latest add DestroyerDarkNess/skill-prompt-architect -g -a opencode' in readme, 'OpenCode GitHub install command')
check('**v3.3.0**' in readme, 'README version')
check('npx skills@latest list -g -a opencode' in readme, 'OpenCode verification command')
engineering = (SKILL / 'references/software-engineering.md').read_text(encoding='utf-8')
required_dimensions = {
    'orchestration', 'discovery', 'planning', 'architecture', 'modularity',
    'language', 'ecosystem', 'framework', 'api', 'quality', 'security',
    'performance', 'persistence', 'integrations', 'ui', 'test_strategy',
    'test_first', 'debugging', 'review', 'verification', 'documentation', 'delivery',
}
found = set(re.findall(r'^\| ([a-z_]+) \| [RC](?:[^|]*) \|', engineering, re.M))
check(found == required_dimensions, f'capability dimensions: missing {required_dimensions-found}, unexpected {found-required_dimensions}')
selection = (SKILL / 'references/skill-discovery.md').read_text(encoding='utf-8')
evaluation = (SKILL / 'references/evaluation.md').read_text(encoding='utf-8')
template = (SKILL / 'assets/master-prompt.md').read_text(encoding='utf-8')
scenarios = (ROOT / 'tests/scenarios.md').read_text(encoding='utf-8')
for profile in ('Minimal', 'Balanced', 'Comprehensive'):
    check(profile in full and profile in selection and profile in readme, f'profile {profile}')
check('Keep the smallest sufficient set' not in selection, 'obsolete global minimization rule')
check('2 * relevance + coverage - cost' not in selection, 'obsolete ranking formula')
check((SKILL / 'references/selection-modes.md').is_file(), 'mode policy')
check('generic fallback is not a justification' in evaluation, 'specialist coverage hard gate')
check('Summary-only mentions fail' in evaluation, 'activation hard gate')
check('dependency direction' in engineering and 'dependency direction' in template, 'architecture artifact')
check('before implementation' in template, 'test-first activation ordering')
for n in range(1, 69):
    check(f'| S{n:02d} |' in scenarios, f'missing regression scenario S{n:02d}')
for file in SKILL.rglob('*.md'):
    for link in re.findall(r'\]\(([^)]+\.md)\)', file.read_text(encoding='utf-8')):
        if '://' not in link:
            check((file.parent / link).is_file(), f'broken relative link: {file.name}: {link}')
check((SKILL / 'scripts/audit_plan.py').is_file(), 'ledger checker')
check((SKILL / 'references/audit-ledger.md').is_file(), 'ledger contract')
check((ROOT / 'tests/test_audit.py').is_file(), 'executable regression tests')
for name in ['self-evolution','user-preferences','adaptive-prompting','experience-learning','feedback-evaluation','strategy-optimization','memory-management']:
    check((SKILL / 'evolution' / (name+'.md')).is_file(), f'evolution reference {name}')
check((SKILL / 'scripts/evolution.py').is_file(), 'adaptive CLI')
check((ROOT / 'tests/test_evolution.py').is_file(), 'adaptive regression tests')
baseline = SKILL / 'profiles/light-v2.1'
expected_hashes = json.loads((ROOT / 'tests/light-v2.1-baseline.json').read_text())
actual_hashes = {str(f.relative_to(baseline)).replace('\\','/'):hashlib.sha256(f.read_bytes()).hexdigest() for f in baseline.rglob('*') if f.is_file()}
check(actual_hashes == expected_hashes, 'exact v2.1 archived baseline')
check('profiles/light-v2.1/workflow.md' in dispatcher and 'full-workflow.md' in dispatcher, 'independent workflow dispatch')
check(len(list(SKILL.rglob('SKILL.md'))) == 1, 'one discoverable skill')
print(f'PASS: {len(actual_hashes)} exact archived v2.1 files; isolated workflow dispatch.')
print(f'PASS: {len(found)} engineering dimensions, 3 profiles, 2 selection modes, coverage/activation/architecture gates, 68 regression scenario definitions.')
print(f'PASS: frontmatter, {len(set(paths))} reference links, {len(expected)} technique entries, README commands and scenario file.')
print('Scope: structural checks only; CLI installation and LLM behavioral evaluation not executed.')
