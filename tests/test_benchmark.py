"""Offline benchmark tests; commands use only a synthetic local acceptance harness."""
import copy
import contextlib
import io
import importlib.util
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

SCRIPT = Path(__file__).resolve().parents[1] / 'skills/skill-prompt-architect/scripts/benchmark.py'
spec = importlib.util.spec_from_file_location('benchmark', SCRIPT)
bm = importlib.util.module_from_spec(spec)
spec.loader.exec_module(bm)


class BenchmarkTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.case = self.root / 'case.json'
        self.workspace = self.root / 'workspace'
        self.workspace.mkdir()
        self.artifact = self.workspace / 'result.txt'
        self.artifact.write_text('correct', encoding='utf-8')
        self.prompt = self.root / 'prompt.txt'
        self.prompt.write_text('generate a correct result', encoding='utf-8')
        for name in ('task','inventory','context','settings'):
            (self.root / (name+'.txt')).write_text(name, encoding='utf-8')
        self.harness = self.root / 'acceptance.py'
        self.harness.write_text('from pathlib import Path\nassert Path("result.txt").read_text() == "correct"\n', encoding='utf-8')
        self.manifest = dict(case_id='synthetic', agent='test-agent', model='test-model', environment='local', harness_files=['acceptance.py'], checks=[dict(id='acceptance', argv=[sys.executable, str(self.harness)], timeout_seconds=5, required=True)])
        self.manifest.update({n+'_file':n+'.txt' for n in ('task','inventory','context','settings')})
        self.save_case()

    def save_case(self):
        self.case.write_text(json.dumps(self.manifest), encoding='utf-8')

    def cli(self,*args):
        out, err = io.StringIO(), io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            rc = bm.main(list(map(str, args)))
        return subprocess.CompletedProcess(args, rc, out.getvalue(), err.getvalue())

    def run_capture(self, variant='baseline', pair='trial-1', execute=True, extra=(), status=0):
        args = ['capture','--case',self.case,'--workspace',self.workspace,'--prompt',self.prompt,'--variant',variant,'--version','3.3.0','--mode','Light','--pair',pair,'--artifact','result.txt',*extra]
        if execute: args.append('--execute-trusted-checks')
        result=self.cli(*args)
        self.assertEqual(result.returncode,status,result.stderr)
        return json.loads(result.stdout) if status==0 else result

    def variants(self, candidate='wrong'):
        b=self.run_capture()
        self.artifact.write_text(candidate,encoding='utf-8')
        c=self.run_capture('candidate')
        return b,c

    def test_actual_pass_and_regression(self):
        b,c=self.variants()
        self.assertEqual(b['checks'][0]['status'],'pass')
        self.assertEqual(c['checks'][0]['status'],'fail')
        self.assertEqual(bm.compare([b],[c])['status'],'regression')
        self.assertNotEqual(b['artifact']['sha256'],c['artifact']['sha256'])
        self.assertEqual(len(c['checks'][0]['stderr_sha256']),64)

    def test_improvement_and_stable(self):
        b,c=self.variants()
        self.assertEqual(bm.compare([c],[b])['status'],'improvement')
        self.artifact.write_text('correct',encoding='utf-8')
        b,c=self.variants('correct')
        self.assertEqual(bm.compare([b],[c])['status'],'no-required-regression-observed')

    def test_both_fail(self):
        self.artifact.write_text('wrong',encoding='utf-8')
        b=self.run_capture(); c=self.run_capture('candidate')
        self.assertEqual(bm.compare([b],[c])['status'],'required-failures')

    def test_not_run_no_execution(self):
        self.harness.write_text('from pathlib import Path\nPath("marker").touch()\n',encoding='utf-8')
        b=self.run_capture(execute=False); c=self.run_capture('candidate',execute=False)
        self.assertFalse((self.workspace/'marker').exists())
        self.assertEqual(b['checks'][0]['status'],'not-run')
        self.assertEqual(bm.compare([b],[c])['status'],'inconclusive')

    def test_timeout(self):
        self.manifest['checks'][0]['argv']=[sys.executable,'-c','import time; time.sleep(3)']
        self.manifest['checks'][0]['timeout_seconds']=1
        self.save_case()
        b=self.run_capture(); c=self.run_capture('candidate',execute=False)
        self.assertEqual(b['checks'][0]['status'],'timeout')
        self.assertEqual(bm.compare([b],[c])['status'],'inconclusive')

    def test_unavailable(self):
        self.manifest['checks'][0]['argv']=[str(self.root/'missing-executable')]
        self.save_case()
        self.assertEqual(self.run_capture()['checks'][0]['status'],'unavailable')

    def test_control_mismatch(self):
        b=self.run_capture()
        (self.root/'inventory.txt').write_text('changed',encoding='utf-8')
        c=self.run_capture('candidate')
        with self.assertRaises(bm.Invalid): bm.compare([b],[c])

    def test_harness_mismatch(self):
        b=self.run_capture()
        self.harness.write_text('pass\n',encoding='utf-8')
        c=self.run_capture('candidate')
        with self.assertRaises(bm.Invalid): bm.compare([b],[c])

    def test_artifact_changed_during_run(self):
        self.harness.write_text('from pathlib import Path\nPath("result.txt").write_text("changed")\n',encoding='utf-8')
        b=self.run_capture(); c=self.run_capture('candidate')
        self.assertFalse(b['unchanged'])
        self.assertEqual(bm.compare([b],[c])['status'],'inconclusive')

    def test_repeated_pairs_and_no_cherry_picking(self):
        b,c=self.variants('correct')
        b2=self.run_capture(pair='trial-2'); c2=self.run_capture('candidate',pair='trial-2')
        self.assertEqual(bm.compare([b,b2],[c,c2])['pair_count'],2)
        with self.assertRaises(bm.Invalid): bm.compare([b,b2],[c])
        with self.assertRaises(bm.Invalid): bm.compare([b,b],[c,c])

    def test_optional_failure_not_gate(self):
        self.manifest['checks'].append(dict(id='optional',argv=[sys.executable,'-c','raise SystemExit(1)'],timeout_seconds=5,required=False))
        self.save_case()
        b,c=self.variants('correct')
        self.assertEqual(bm.compare([b],[c])['status'],'no-required-regression-observed')

    def test_observations_not_quality_gate(self):
        p=self.root/'review.json'; p.write_text('{"user_satisfaction":5}',encoding='utf-8')
        m=self.root/'metrics.json'; m.write_text('{"input_tokens":123}',encoding='utf-8')
        b=self.run_capture(); self.artifact.write_text('wrong',encoding='utf-8')
        c=self.run_capture('candidate',extra=('--review',p,'--metrics',m))
        self.assertEqual(c['human_review']['user_satisfaction'],5)
        self.assertEqual(c['reported_metrics']['input_tokens'],123)
        self.assertEqual(bm.compare([b],[c])['status'],'regression')
        p.write_text('{"user_satisfaction":99}',encoding='utf-8')
        self.run_capture(extra=('--review',p),status=2)

    def test_invalid_exit_evidence(self):
        b,c=self.variants(); c['checks'][0]['exit_code']=0
        with self.assertRaises(bm.Invalid): bm.compare([b],[c])

    def test_output_no_overwrite_and_no_raw_text(self):
        p=self.root/'report.json'
        b=self.run_capture(extra=('--output',p))
        self.assertEqual(json.loads(p.read_text()),b)
        self.assertNotIn('generate a correct result',p.read_text())
        self.assertNotIn(str(self.harness),p.read_text())
        self.run_capture(extra=('--output',p),status=2)
        self.assertEqual(json.loads(p.read_text()),b)

    def test_compare_cli_exit(self):
        b,c=self.variants(); paths=[self.root/'b.json',self.root/'c.json']
        for p,r in zip(paths,(b,c)): p.write_text(json.dumps(r),encoding='utf-8')
        result=self.cli('compare','--baseline',paths[0],'--candidate',paths[1])
        self.assertEqual(result.returncode,1)
        self.assertEqual(json.loads(result.stdout)['status'],'regression')

    def test_path_escape(self):
        self.manifest['task_file']='../escape'; self.save_case()
        self.run_capture(status=2)

    def test_duplicate_checks(self):
        self.manifest['checks'].append(copy.deepcopy(self.manifest['checks'][0])); self.save_case()
        self.run_capture(status=2)

    def test_snapshot_deduplicates_and_ignores_cache(self):
        d=self.workspace/'__pycache__'; d.mkdir(); (d/'cache.pyc').write_bytes(b'x')
        one=bm.snapshot(self.workspace,['result.txt'])
        self.assertEqual(bm.snapshot(self.workspace,['.','result.txt']),one)

    def test_distinct_mode_same_version(self):
        b,c=self.variants('correct'); c['mode']='Full'; c['variant']='baseline'
        self.assertEqual(bm.compare([b],[c])['status'],'no-required-regression-observed')


if __name__=='__main__': unittest.main()
