"""Offline structural smoke test. No LLM, package install, or network needed."""
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parents[1]
SKILL = ROOT / 'skills' / 'skill-prompt-architect'

def check(condition, message):
    if not condition:
        raise SystemExit(f'FAIL: {message}')

text = (SKILL / 'SKILL.md').read_text(encoding='utf-8')
check(text.startswith('---\n'), 'frontmatter opening')
parts = text.split('---\n', 2)
check(len(parts) == 3, 'frontmatter closing')
front = parts[1]
match = re.search(r'^name: ([a-z0-9-]+)$', front, re.M)
check(match and match.group(1) == SKILL.name and len(match.group(1)) <= 64, 'skill name')
match = re.search(r'^description: >-\n((?:  .+\n)+)', front, re.M)
check(match and 0 < len(' '.join(line.strip() for line in match.group(1).splitlines())) <= 1024, 'description length')
paths = re.findall(r'\]\(((?:references|assets)/[^)]+)\)', text)
check(len(set(paths)) == 8, 'reference index coverage')
for path in paths:
    check((SKILL / path).is_file(), f'missing reference {path}')
techniques = (SKILL / 'references/techniques.md').read_text(encoding='utf-8')
expected = ['Zero-shot', 'Few-shot', 'Chain-of-Thought (CoT)', 'Meta Prompting', 'Self-Consistency', 'Generate Knowledge Prompting', 'Prompt Chaining', 'Tree of Thoughts (ToT)', 'Retrieval Augmented Generation (RAG)', 'Automatic Reasoning and Tool-use (ART)', 'Automatic Prompt Engineer (APE)', 'Active-Prompt', 'Directional Stimulus Prompting', 'Program-Aided Language Models (PAL)', 'ReAct', 'Reflexion', 'Multimodal CoT', 'Graph Prompting']
for name in expected:
    check(f'| {name} |' in techniques, f'missing technique {name}')
for file in [ROOT / 'README.md', ROOT / 'tests/scenarios.md', SKILL / 'references/skill-discovery.md']:
    check(file.is_file(), f'missing file {file.name}')
readme = (ROOT / 'README.md').read_text(encoding='utf-8')
check('npx skills@latest add . --skill skill-prompt-architect -g -a opencode' in readme, 'OpenCode install command')
check('npx skills@latest list -g -a opencode' in readme, 'OpenCode verification command')
print(f'PASS: frontmatter, {len(set(paths))} reference links, {len(expected)} technique entries, README commands and scenario file.')
print('Scope: structural checks only; CLI installation and LLM behavioral evaluation not executed.')
