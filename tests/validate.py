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
cards = {p.stem: p.read_text(encoding='utf-8') for p in (SKILL / 'dispatch').glob('*.md')}
card_hashes = json.loads((ROOT / 'tests/dispatch-v5.0-baseline.json').read_text(encoding='utf-8'))
# Normalize only the link rebase; preserve the entire old paragraph and heading.
actual_card_hashes = {name: hashlib.sha256(body.replace('](../', '](').encode('utf-8')).hexdigest() for name, body in cards.items()}
routing_patch = json.loads((ROOT / 'tests/routing-default-patch.json').read_text())
check(routing_patch['original_sha256'] == card_hashes['routing'], 'original routing baseline retained')
card_hashes['routing'] = routing_patch['patched_sha256']
check(actual_card_hashes == card_hashes, 'v5.0 dispatch cards with Auto-default routing patch')
for name in cards:
    check(f'dispatch/{name}.md' in dispatcher, f'unlinked dispatch card {name}')
policy = dispatcher + '\n' + '\n'.join(cards.values())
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
check("version: '5.6.0'" in front, 'version metadata')
for path in paths:
    check((SKILL / path).is_file(), f'missing reference {path}')
techniques = (SKILL / 'references/techniques.md').read_text(encoding='utf-8')
expected = ['Zero-shot', 'Few-shot', 'Chain-of-Thought (CoT)', 'Meta Prompting', 'Self-Consistency', 'Generate Knowledge Prompting', 'Prompt Chaining', 'Tree of Thoughts (ToT)', 'Retrieval Augmented Generation (RAG)', 'Automatic Reasoning and Tool-use (ART)', 'Automatic Prompt Engineer (APE)', 'Active-Prompt', 'Directional Stimulus Prompting', 'Program-Aided Language Models (PAL)', 'ReAct', 'Reflexion', 'Multimodal CoT', 'Graph Prompting']
for name in expected:
    check(f'| {name} |' in techniques, f'missing technique {name}')
for file in [ROOT / 'README.md', ROOT / 'tests/scenarios.md', SKILL / 'references/skill-discovery.md']:
    check(file.is_file(), f'missing file {file.name}')
readme = (ROOT / 'README.md').read_text(encoding='utf-8')
check('npx skills@latest add DestroyerDarkNess/skill-prompt-architect -g' in readme, 'optional generic install command')
check('**v5.6.0**' in readme, 'README version')
check('npx skills@latest list -g' in readme and 'native installation/loading mechanism' in readme, 'optional generic verification and native installation')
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
scenario_ids = list(range(1, 179)) + list(range(206, 224))
for n in scenario_ids:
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
patch = json.loads((ROOT / 'tests/light-host-portability-patch.json').read_text())
check(set(patch) == {'workflow.md', 'references/skill-discovery.md'}, 'only discovery files may depart from Light baseline')
for name, entry in patch.items():
    check(entry['original_sha256'] == expected_hashes[name], f'original baseline retained: {name}')
    expected_hashes[name] = entry['patched_sha256']
check(actual_hashes == expected_hashes, 'v2.1 baseline with discovery-only compatibility patch')
check('profiles/light-v2.1/workflow.md' in dispatcher and 'full-workflow.md' in dispatcher, 'independent workflow dispatch')
check(len(list(SKILL.rglob('SKILL.md'))) == 1, 'one discoverable skill')
check((SKILL / 'scripts/benchmark.py').is_file(), 'benchmark CLI')
check((ROOT / 'tests/test_benchmark.py').is_file(), 'benchmark tests')
check('benchmark/workflow.md' in policy and 'skip the benchmark references and CLI entirely' in policy, 'explicit benchmark dispatch')
for file in ('scripts/consistency.py', 'scripts/knowledge.py', 'consistency/workflow.md', 'consistency/ledger.md', 'knowledge/workflow.md', 'knowledge/cli.md'):
    check((SKILL / file).is_file(), f'v3.5 module {file}')
check('Do not invoke the semantic auditor for ordinary generation unless explicitly requested' in policy, 'optional semantic audit routing')
check((ROOT / 'tests/test_consistency.py').is_file() and (ROOT / 'tests/test_knowledge.py').is_file(), 'v3.5 regression tests')
for file in ('scripts/intelligence.py', 'intelligence/workflow.md', 'intelligence/cli.md'):
    check((SKILL / file).is_file(), f'v3.6 module {file}')
check((ROOT / 'tests/test_intelligence.py').is_file(), 'intelligence tests')
check('Optional skill intelligence (advisory, independent operation)' in policy, 'advisory intelligence routing')
for file in ('scripts/context_budget.py', 'scripts/skill_gaps.py', 'context-budget/workflow.md', 'context-budget/ledger.md', 'skill-gaps/workflow.md', 'skill-gaps/ledger.md'):
    check((SKILL / file).is_file(), f'v3.7 module {file}')
check((ROOT / 'tests/test_context_budget.py').is_file() and (ROOT / 'tests/test_skill_gaps.py').is_file(), 'v3.7 regression tests')
check('Optional context budgeting and external gap discovery (independent operations)' in policy, 'optional v3.7 dispatch')
for file in ('scripts/routing.py', 'scripts/optimize.py', 'routing/workflow.md', 'optimization/workflow.md', 'optimization/cli.md'):
    check((SKILL / file).is_file(), f'v4.0 module {file}')
check((ROOT / 'tests/test_routing.py').is_file() and (ROOT / 'tests/test_optimization.py').is_file(), 'v4.0 regression tests')
check('For Auto (default or explicit)' in policy and 'No automatic LLM invocation' in policy, 'optional v4.0 dispatch')
print(f'PASS: {len(actual_hashes)} Light files verified (8 exact originals, 2 discovery-only patched); isolated workflow dispatch.')
print(f'PASS: {len(found)} engineering dimensions, 3 profiles, 2 selection modes, coverage/activation/architecture gates, {len(scenario_ids)} regression scenario definitions.')
print(f'PASS: frontmatter, {len(set(paths))} reference links, {len(expected)} technique entries, README commands and scenario file.')
print('Scope: structural checks only; CLI installation and LLM behavioral evaluation not executed.')
for file in ('scripts/research.py', 'research/workflow.md', 'research/ledger.md'):
    check((SKILL / file).is_file(), f'v4.1 module {file}')
check((ROOT / 'tests/test_research.py').is_file(), 'research tests')
check('Optional pre-design Research Engine and Evidence Registry' in policy and 'skip it for ordinary self-contained generation' in policy, 'research routing')

for file in ('scripts/requirements.py', 'requirements/workflow.md', 'requirements/ledger.md'):
    check((SKILL / file).is_file(), f'v4.2 module {file}')
check((ROOT / 'tests/test_requirements.py').is_file(), 'requirements tests')
check('Optional pre-design Requirements Intelligence' in policy and 'Skip this module for ordinary generation unless explicitly requested' in policy, 'requirements routing')

for file in ('scripts/strategy.py', 'strategy/workflow.md', 'strategy/ledger.md'):
    check((SKILL / file).is_file(), f'v4.3 module {file}')
check((ROOT / 'tests/test_strategy.py').is_file(), 'strategy tests')
check('Optional pre-design Strategic Decision and Feasibility' in policy and 'Skip strategic analysis for ordinary generation unless explicitly requested' in policy, 'optional strategy routing')
for theme in ('light', 'dark'):
    check((ROOT / f'assets/readme/strategy-{theme}.svg').is_file(), f'strategy artwork {theme}')

for file in ('scripts/critic.py', 'critic/workflow.md', 'critic/ledger.md'):
    check((SKILL / file).is_file(), f'v4.4 module {file}')
check((ROOT / 'tests/test_critic.py').is_file(), 'critic tests')
check('Optional Adversarial Critic' in policy and 'Skip adversarial critique for ordinary generation unless explicitly requested' in policy, 'optional critic routing')
for theme in ('light', 'dark'):
    check((ROOT / f'assets/readme/critic-{theme}.svg').is_file(), f'critic artwork {theme}')

for file in ('scripts/planning.py', 'planning/workflow.md', 'planning/ledger.md'):
    check((SKILL / file).is_file(), f'v4.5 module {file}')
check((ROOT / 'tests/test_planning.py').is_file(), 'planning tests')
check('Optional Planning & Dependency Engine' in policy and 'Skip dependency planning for ordinary generation unless explicitly requested' in policy, 'optional planning routing')
for theme in ('light', 'dark'):
    check((ROOT / f'assets/readme/planning-{theme}.svg').is_file(), f'planning artwork {theme}')

for file in ('scripts/orchestration.py', 'orchestration/workflow.md', 'orchestration/ledger.md'):
    check((SKILL / file).is_file(), f'v5.0 module {file}')
check((ROOT / 'tests/test_orchestration.py').is_file(), 'orchestration tests')
check('adaptive orchestration by default' in dispatcher and 'direct Light or Full request without orchestration' in dispatcher, 'adaptive/direct routing')
for theme in ('light', 'dark'):
    check((ROOT / f'assets/readme/orchestration-{theme}.svg').is_file(), f'orchestration artwork {theme}')
print('PASS: v5.0 orchestration references and dispatch policy.')
for filename in ('tests/release_check.py', 'tests/test_release.py', 'tests/host-evaluation.md'):
    check((ROOT / filename).is_file(), f'missing release resource {filename}')
check(len(cards) == 13, 'all optional dispatch cards retained')
print('PASS: 13 hash-checked dispatch cards (routing policy patched); release resources present.')

for filename in ('scripts/behavior.py', 'behavior/workflow.md', 'behavior/cli.md', 'behavior/adapters/opencode.py'):
    check((SKILL / filename).is_file(), f'missing behavior resource {filename}')
check((ROOT / 'tests/test_behavior.py').is_file(), 'behavior tests')
check('behavior/workflow.md' in dispatcher and 'Do not run host trials during ordinary prompt generation' in dispatcher, 'explicit behavioral dispatch')
for theme in ('light', 'dark'):
    check((ROOT / f'assets/readme/behavior-{theme}.svg').is_file(), f'behavior artwork {theme}')
print('PASS: v5.2 controlled behavioral evaluation resources.')

for filename in ('scripts/host_protocol.py', 'behavior/host-protocol.md'):
    check((SKILL / filename).is_file(), f'missing portable resource {filename}')
check((ROOT / 'tests/test_host_protocol.py').is_file(), 'portable host tests')
check('never require a host-specific adapter' in dispatcher, 'host-neutral policy')
print('PASS: v5.2.1 universal host protocol resources.')

check((SKILL / 'references/host-discovery.md').is_file(), 'shared host-neutral discovery policy')
check((ROOT / 'tests/test_host_discovery.py').is_file(), 'host discovery regression tests')
check('Mandatory portability invariant' in dispatcher, 'unconditional portability policy')
print('PASS: v5.2.2 host-neutral discovery resources.')

for filename in ('scripts/lifecycle.py', 'lifecycle/workflow.md', 'lifecycle/ledger.md'):
    check((SKILL / filename).is_file(), f'missing lifecycle resource {filename}')
check((ROOT / 'tests/test_lifecycle.py').is_file(), 'lifecycle tests')
check('Engineering mode defaults to Auto; project lifecycle defaults to Hybrid' in dispatcher, 'new defaults')
check('schema 2' in dispatcher and 'lifecycle/workflow.md' in dispatcher, 'mandatory lifecycle dispatch')
check('## Release Highlights' not in readme and '## Repository Layout' not in readme, 'obsolete README sections removed')
for theme in ('light', 'dark'):
    check((ROOT / f'assets/readme/lifecycle-{theme}.svg').is_file(), f'lifecycle artwork {theme}')
print('PASS: v5.4.0 independent lifecycle and Auto-default routing resources.')

for filename in ('scripts/operation.py', 'operation/workflow.md', 'operation/ledger.md'):
    check((SKILL / filename).is_file(), f'missing native operation resource {filename}')
check((ROOT / 'tests/test_operation.py').is_file(), 'native operation tests')
check('Direct is the default operation; Prompt is an explicit output request' in dispatcher, 'native default')
check('operation/workflow.md' in dispatcher, 'operation contract')
for retired in ('hooks', 'scripts/prompt_hook.py', 'scripts/install_hook.py', 'scripts/compiler_bridge.py'):
    check(not (SKILL / retired).exists(), f'retired integration present: {retired}')
check(not (ROOT / 'install.ps1').exists(), 'retired installer')
check('Automatic Prompt Hook' not in readme, 'retired README feature')
print('PASS: native Direct/Prompt operation; retired integration absent.')

ui_workflow = SKILL / 'ui-references/workflow.md'
check('ui-references/workflow.md' in dispatcher, 'bundled UI references dispatch from the shared entrypoint')
check(ui_workflow.is_file(), 'bundled UI references workflow')
catalog = ui_workflow.parent / 'catalog'
index = catalog / 'index.txt'
check(index.is_file(), 'bundled UI references index')
check((catalog / 'LICENSE').is_file(), 'upstream UI catalog license')
entries = re.findall(r'^- \[[^\]]+\]\(([a-z0-9][a-z0-9.-]*\.txt)\) — \S', index.read_text(encoding='utf-8'), re.M)
check(len(entries) == len(set(entries)) == 134, 'complete pinned UI references index with unique entries')
check(set(entries) == {path.name for path in catalog.glob('*.txt') if path != index}, 'every indexed UI reference is available offline')
for name in entries:
    check((catalog / name).stat().st_size > 0, f'empty bundled UI reference: {name}')
print('PASS: shared UI reference dispatch and licensed, offline catalog of 134 references.')
