"""Additional release regressions: actual CLI handoffs and memory input hygiene."""
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

from test_orchestration import delivery, request, o

ROOT = Path(__file__).resolve().parents[1]
SCRIPTS = ROOT / 'skills/skill-prompt-architect/scripts'


class ReleaseTests(unittest.TestCase):
    def invoke(self, script, *args, data=None, raw=None):
        return subprocess.run([sys.executable, str(SCRIPTS / script), *args],
                              input=raw if raw is not None else json.dumps(data) if data is not None else '',
                              text=True, capture_output=True, timeout=15)

    def test_complete_adaptive_delivery_cli(self):
        p = self.invoke('orchestration.py', 'audit', '-', data=delivery(request(o.SIGNALS)))
        self.assertEqual(p.returncode, 0, p.stderr)
        result = json.loads(p.stdout)
        self.assertEqual(result['status'], 'review_ready_attestation')
        self.assertEqual(result['mode'], 'Light')
        self.assertFalse(result['blockers'])

    def test_blocked_adaptive_delivery_cli(self):
        data = delivery(request(o.SIGNALS))
        del data['ledgers']['consistency']
        p = self.invoke('orchestration.py', 'audit', '-', data=data)
        self.assertEqual(p.returncode, 2, p.stderr)
        self.assertIn('missing:consistency', json.loads(p.stdout)['blockers'])

    def test_stale_delivery_cli(self):
        data = delivery(request(o.SIGNALS))
        data['prompt'] += ' Unreviewed change.'
        p = self.invoke('orchestration.py', 'audit', '-', data=data)
        self.assertEqual(p.returncode, 1, p.stdout)

    def test_adaptive_memory_json_rejects_duplicate_and_nonfinite(self):
        with tempfile.TemporaryDirectory() as tmp:
            db = str(Path(tmp) / 'memory.sqlite3')
            p = self.invoke('evolution.py', '--db', db, 'enable')
            self.assertEqual(p.returncode, 0, p.stderr)
            for raw in ('{"domain":"software","domain":"other"}', '{"domain":NaN}', '{"domain":Infinity}'):
                with self.subTest(raw=raw):
                    p = self.invoke('evolution.py', '--db', db, 'register', '-', raw=raw)
                    self.assertEqual(p.returncode, 2)
                    self.assertRegex(json.loads(p.stderr)['error'], 'duplicate JSON key|non-finite JSON constant')
            p = self.invoke('evolution.py', '--db', db, 'status')
            self.assertEqual(json.loads(p.stdout)['counts']['runs'], 0)

    def test_adaptive_memory_rejects_oversized_file(self):
        with tempfile.TemporaryDirectory() as tmp:
            db = str(Path(tmp) / 'memory.sqlite3')
            file = Path(tmp) / 'large.json'
            file.write_text(' ' * 65537, encoding='utf-8')
            p = self.invoke('evolution.py', '--db', db, 'enable')
            self.assertEqual(p.returncode, 0, p.stderr)
            p = self.invoke('evolution.py', '--db', db, 'register', str(file))
            self.assertEqual(p.returncode, 2)
            self.assertEqual(json.loads(p.stderr)['error'], 'input too large')


if __name__ == '__main__':
    unittest.main()
