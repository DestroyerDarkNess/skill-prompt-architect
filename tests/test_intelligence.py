"""Offline tests of actual files, evidence anchors and isolated SQLite graphs."""
import contextlib
import io
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

SCRIPTS = Path(__file__).resolve().parents[1] / 'skills/skill-prompt-architect/scripts'
sys.path.insert(0, str(SCRIPTS))
import intelligence as intel


class IntelligenceTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        self.g = self.root / 'global'; self.g.mkdir()
        self.p = self.root / 'project'; self.p.mkdir()
        self.db_path = self.root / 'graph.sqlite3'
        self.roots = [f'global={self.g}', f'project={self.p}']
        self.ctx = {'domain': 'software', 'stack': ['python', 'fastapi']}
        self.write(self.g, 'python-pro', 'Use strict typing.\nUse mypy.')
        self.write(self.g, 'modern-python', 'Use uv.\nUse ty.')
        self.write(self.p, 'fastapi-expert', 'Use thin routes.')

    def write(self, root, name, body, folder=None):
        target = root / (folder or name); target.mkdir(exist_ok=True)
        path = target / 'SKILL.md'
        path.write_text(f'---\nname: {name}\ndescription: test\n---\n{body}\n', encoding='utf-8')
        return path

    def live(self):
        return intel.scan(self.roots)

    def ident(self, live, name):
        return next(x['id'] for x in live['skills'] if x['name'] == name)

    def proof(self, live, name, line=5):
        ident = self.ident(live, name)
        lines = Path(live['paths'][ident][0]).read_text().splitlines()
        return {'start': line, 'end': line, 'sha256': intel.digest(lines[line-1].encode())}

    def initialize(self, db):
        db.execute('UPDATE settings SET enabled=1 WHERE id=1')
        live = self.live()
        intel.sync(db, 'work', live)
        return live

    def edge(self, live, kind='conflict'):
        return {'a': self.ident(live, 'python-pro'), 'b': self.ident(live, 'modern-python'), 'kind': kind, 'context': self.ctx,
                'tag': 'type-checker', 'evidence_a': self.proof(live, 'python-pro', 6), 'evidence_b': self.proof(live, 'modern-python', 6)}

    def profile(self, live):
        return {'skill': self.ident(live, 'python-pro'), 'context': self.ctx, 'capabilities': [{'tag': 'typing', 'evidence': self.proof(live, 'python-pro')}]}

    def cli(self, *args):
        return subprocess.run([sys.executable, str(SCRIPTS / 'intelligence.py'), '--db', str(self.db_path), *args], capture_output=True, text=True, timeout=10)

    def test_scan_is_read_only(self):
        result = self.cli('scan', '--root', self.roots[0], '--root', self.roots[1])
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(len(json.loads(result.stdout)['skills']), 3)
        self.assertFalse(self.db_path.exists())

    def test_status_does_not_create(self):
        result = self.cli('status')
        self.assertEqual(json.loads(result.stdout), {'enabled': False, 'initialized': False, 'inventories': 0})
        self.assertFalse(self.db_path.exists())

    def test_deterministic_scan(self):
        a, b = self.live(), intel.scan(list(reversed(self.roots)))
        self.assertTrue(a['complete']); self.assertEqual(a['fingerprint'], b['fingerprint'])

    def test_duplicate_scope(self):
        self.write(self.p, 'python-pro', 'Project variant')
        live = self.live()
        self.assertEqual(len(live['duplicate_names']['python-pro']), 2)
        self.assertEqual(len(live['skills']), 4)

    def test_same_scope_identical_deduplicated(self):
        self.write(self.g, 'python-pro', 'Use strict typing.\nUse mypy.', folder='duplicate')
        live = self.live()
        self.assertEqual(len(live['skills']), 3)
        self.assertEqual(len(live['paths'][self.ident(live, 'python-pro')]), 2)

    def test_same_scope_different_revision_duplicate(self):
        self.write(self.g, 'python-pro', 'Different instructions', folder='duplicate')
        self.assertEqual(len(self.live()['duplicate_names']['python-pro']), 2)

    def test_invalid_file_incomplete(self):
        (self.g / 'python-pro' / 'SKILL.md').write_text('missing frontmatter')
        self.assertFalse(self.live()['complete'])

    def test_missing_root_incomplete(self):
        self.assertFalse(intel.scan([f'global={self.root / "absent"}'])['complete'])

    def test_direct_root(self):
        self.assertEqual(len(intel.scan([f'global={self.g / "python-pro"}'])['skills']), 1)

    def test_symlink_requires_opt_in(self):
        try:
            (self.p / 'link').symlink_to(self.g / 'python-pro', target_is_directory=True)
        except OSError:
            self.skipTest('symlinks unavailable')
        self.assertFalse(self.live()['complete'])
        self.assertTrue(intel.scan(self.roots, follow=True)['complete'])

    def test_disabled_sync(self):
        with intel.connect(self.db_path, create=True) as db:
            with self.assertRaises(ValueError):
                intel.sync(db, 'work', self.live())

    def test_graph_and_profile(self):
        with intel.connect(self.db_path, create=True) as db:
            live = self.initialize(db)
            intel.add_profile(db, 'work', live, self.profile(live))
            intel.add_edge(db, 'work', live, self.edge(live))
            graph = intel.graph(db, 'work', live, intel.context(self.ctx))
            self.assertEqual(len(graph['edges']), 1)
            self.assertEqual(len(graph['profiles']), 1)
            self.assertEqual(graph['edges'][0]['status'], 'agent_attested')
            self.assertNotIn(str(self.root), intel.dump(graph))
            self.assertNotIn('Use mypy', intel.dump(graph))

    def test_context_and_inventory_isolation(self):
        with intel.connect(self.db_path, create=True) as db:
            live = self.initialize(db)
            intel.add_edge(db, 'work', live, self.edge(live))
            intel.sync(db, 'other', live)
            self.assertFalse(intel.graph(db, 'other', live, intel.context(self.ctx))['edges'])
            self.assertFalse(intel.graph(db, 'work', live, intel.context({'domain': 'software', 'stack': ['rust']}))['edges'])

    def test_wrong_hash_rejected(self):
        with intel.connect(self.db_path, create=True) as db:
            live = self.initialize(db)
            edge = self.edge(live); edge['evidence_a']['sha256'] = '0' * 64
            with self.assertRaisesRegex(ValueError, 'hash mismatch'):
                intel.add_edge(db, 'work', live, edge)

    def test_changed_during_anchor_rejected(self):
        live = self.live(); ident = self.ident(live, 'python-pro'); proof = self.proof(live, 'python-pro')
        self.write(self.g, 'python-pro', 'Use strict typing.\nUse ty.')
        with self.assertRaisesRegex(ValueError, 'changed'):
            intel.anchor(live, ident, proof)

    def test_change_invalidates_incident_edges_and_profiles(self):
        with intel.connect(self.db_path, create=True) as db:
            live = self.initialize(db)
            intel.add_edge(db, 'work', live, self.edge(live)); intel.add_profile(db, 'work', live, self.profile(live))
            self.write(self.g, 'python-pro', 'Use different tooling')
            updated = self.live()
            with self.assertRaisesRegex(ValueError, 'changed'):
                intel.graph(db, 'work', updated, intel.context(self.ctx))
            delta = intel.sync(db, 'work', updated)
            self.assertEqual(delta['changed_names'], [{'scope': 'global', 'name': 'python-pro'}])
            graph = intel.graph(db, 'work', updated, intel.context(self.ctx))
            self.assertFalse(graph['edges']); self.assertFalse(graph['profiles'])
            self.write(self.g, 'python-pro', 'Use strict typing.\nUse mypy.')
            reverted = self.live(); intel.sync(db, 'work', reverted)
            self.assertFalse(intel.graph(db, 'work', reverted, intel.context(self.ctx))['edges'])

    def test_unrelated_change_preserves_edges(self):
        with intel.connect(self.db_path, create=True) as db:
            live = self.initialize(db); intel.add_edge(db, 'work', live, self.edge(live))
            self.write(self.p, 'fastapi-expert', 'Changed routes')
            updated = self.live(); intel.sync(db, 'work', updated)
            self.assertEqual(len(intel.graph(db, 'work', updated, intel.context(self.ctx))['edges']), 1)

    def test_incomplete_sync_preserves_cache(self):
        with intel.connect(self.db_path, create=True) as db:
            live = self.initialize(db)
            bad = intel.scan(self.roots + [f'host={self.root / "missing"}'])
            with self.assertRaises(ValueError):
                intel.sync(db, 'work', bad)
            self.assertEqual(intel.saved(db, 'work')['fingerprint'], live['fingerprint'])

    def test_symmetric_vs_directional(self):
        with intel.connect(self.db_path, create=True) as db:
            live = self.initialize(db)
            for kind, count in [('conflict', 1), ('depends_on', 3)]:
                edge = self.edge(live, kind)
                intel.add_edge(db, 'work', live, edge)
                edge['a'], edge['b'] = edge['b'], edge['a']
                edge['evidence_a'], edge['evidence_b'] = edge['evidence_b'], edge['evidence_a']
                intel.add_edge(db, 'work', live, edge)
                self.assertEqual(len(intel.graph(db, 'work', live, intel.context(self.ctx))['edges']), count)

    def test_cli_lifecycle(self):
        self.assertEqual(self.cli('enable').returncode, 0)
        args = ['--inventory', 'work', '--root', self.roots[0], '--root', self.roots[1]]
        self.assertEqual(self.cli('sync', *args).returncode, 0)
        self.assertEqual(self.cli('graph', *args, '--domain', 'software').returncode, 0)
        self.assertEqual(self.cli('disable').returncode, 0)
        self.assertNotEqual(self.cli('graph', *args, '--domain', 'software').returncode, 0)
        self.assertNotEqual(self.cli('reset').returncode, 0)
        self.assertEqual(self.cli('reset', '--confirm').returncode, 0)
        self.assertEqual(json.loads(self.cli('status').stdout)['inventories'], 0)

    def test_anchor_cli(self):
        live = self.live(); ident = self.ident(live, 'python-pro')
        result = self.cli('anchor', ident, '5', '5', '--root', self.roots[0], '--root', self.roots[1])
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(json.loads(result.stdout), self.proof(live, 'python-pro'))

    def test_remove_skill_invalidates_edge(self):
        with intel.connect(self.db_path, create=True) as db:
            live = self.initialize(db); intel.add_edge(db, 'work', live, self.edge(live))
            (self.g / 'python-pro' / 'SKILL.md').unlink()
            updated = self.live(); delta = intel.sync(db, 'work', updated)
            self.assertEqual(len(delta['removed']), 1)
            self.assertFalse(intel.graph(db, 'work', updated, intel.context(self.ctx))['edges'])


if __name__ == '__main__':
    unittest.main()
