"""Local E1 timing checks. No forecast scores or campaign data are written."""
import json
import fcntl
import os
import subprocess
import sys
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

import probe_e1 as p
from probe_e1 import torch, np


class TimingTest(unittest.TestCase):
    def test_enrollment_rejects_drift_and_failed_checks(self):
        with patch.dict(p.enroll.LOCKED, {'panel.csv': 'wrong'}):
            with self.assertRaises(ValueError):
                p.windows('COL-M', 'COL')
        with patch.object(p.enroll, 'run', return_value=([], [], [{'track': 'COL-M'}])):
            with self.assertRaises(ValueError):
                p.windows('COL-M', 'COL')

    def test_constant_features_and_bad_input(self):
        z, mask = p.standardize(np.array([[1., .1], [2., .1], [3., .1]]))
        self.assertEqual(mask, [False, True])
        self.assertTrue((z[:, 1] == 0).all())
        with self.assertRaises(ValueError):
            p.standardize(np.array([[np.nan]]))

    def test_ladder_exhaustion_and_final_state_checks(self):
        x = torch.ones(1, 2)
        for field, value in [('contraction_ratio', .51), ('converged_frac', 0.),
                             ('res_norm', 2e-10), ('balance_err', -2e-8),
                             ('res_norm', float('nan'))]:
            net = p.Shell('ph', 16)
            aux = dict(res_norm=torch.tensor([0.]), balance_err=torch.tensor([0.]),
                       contraction_ratio=.3, converged_frac=torch.tensor(1.),
                       fallback=torch.tensor([False]), iters=4)
            aux[field] = torch.tensor([value]) if field != 'contraction_ratio' else value
            with patch.object(net.core, 'substep', return_value=(x, aux)) as fn:
                with self.assertRaises(ArithmeticError, msg=field):
                    net.month(x, x)
                if field == 'contraction_ratio':
                    self.assertEqual([c.args[2] for c in fn.call_args_list], [.5, .25, .125, .0625])

    def test_phase_diagnostics_and_matching(self):
        widths, counts = p.matched_widths()
        self.assertEqual(widths, {'ph': 16, 'a': 13, 'b': 57})
        self.assertEqual(counts, {'ph': 1229, 'a': 1215, 'b': 1231})
        row = p.fit('ph', widths['ph'], p.windows('four-Q', 'COL'), (2, 3, 4), steps=2)
        for phase, n in [('training', 8), ('prediction', 4)]:
            stats = row[phase]
            self.assertEqual(sum(stats['substeps'].values()), n)
            self.assertLessEqual(stats['balance'], 1e-8)
            self.assertLessEqual(stats['residual'], 1e-10)

    def test_b_has_one_learned_additive_input_map(self):
        torch.manual_seed(0)
        field = p.core('b', 57)
        x = torch.tensor([[1., -2.], [-4., 3.]])
        w = torch.tensor([[2., -.5], [2., -.5]])
        free = field.rate(x, x, torch.zeros_like(w))[0]
        forced = field.rate(x, x, w)[0]
        effect = forced - free
        torch.testing.assert_close(effect[0], effect[1])
        torch.testing.assert_close(free, -1.5*x + field.f(x))
        torch.testing.assert_close(effect, w @ field.G.T)
        self.assertIs(dict(field.named_parameters())['G'], field.G)
        effect.sum().backward()
        torch.testing.assert_close(field.G.grad, w.sum(0).expand(2, 2))

    def test_cache_equivalence_after_optimizer_update(self):
        torch.manual_seed(7)
        a = p.Shell('b', 57, cached=False)
        b = p.Shell('b', 57, cached=True)
        b.load_state_dict(a.state_dict())
        history, w = torch.randn(4, 18), torch.randn(4, 3, 2)
        opts = [torch.optim.Adam(net.parameters(), lr=.01) for net in (a, b)]
        for _ in range(2):
            outputs = []
            for net, opt in zip((a, b), opts):
                opt.zero_grad()
                layer = net.core.f_layers[0]
                calls = []
                original = layer.weight_sn
                def record():
                    calls.append(torch.is_grad_enabled())
                    return original()
                with patch.object(layer, 'weight_sn', side_effect=record):
                    y = net.forecast(history, w, 3)
                    self.assertEqual(calls.count(False) == 1, net is b)
                    self.assertGreater(calls.count(True), 1)
                outputs.append(y.detach())
                (y.square().mean() + net.log_sigma).backward()
                opt.step()
            torch.testing.assert_close(*outputs, rtol=0, atol=0)
            self.assertEqual(a.stats['substeps'], b.stats['substeps'])
            for x, y in zip(a.parameters(), b.parameters()):
                torch.testing.assert_close(x.grad, y.grad, rtol=0, atol=0)
                torch.testing.assert_close(x, y, rtol=0, atol=0)

    def test_exclusive_directory_and_failed_resume(self):
        import local_probe as q
        with tempfile.TemporaryDirectory() as d:
            path = Path(d)
            fd = os.open(path, os.O_RDONLY | os.O_DIRECTORY)
            try:
                fcntl.flock(fd, fcntl.LOCK_EX)
                proc = subprocess.run([sys.executable, '-B', str(p.HERE/'probe_e1.py'),
                                       '--out', d, '--workers', '2', '--steps', '1'],
                                      capture_output=True, text=True, timeout=20)
                self.assertNotEqual(proc.returncode, 0)
                self.assertIn('BlockingIOError', proc.stderr)
                self.assertFalse(list(path.iterdir()))
            finally:
                os.close(fd)
            with patch.object(p, 'fit', side_effect=ArithmeticError('solver rejected')):
                result = q.measure(('monthly', 'b', 57, 300, True, {}))
            self.assertEqual(result['status'], 'failed')
            self.assertIn('solver rejected', result['error'])

    def test_trajectory_comparator(self):
        import compare_b
        result = compare_b.compare(p.PROBES['quarterly'], steps=3)
        self.assertEqual(result['width'], 57)
        self.assertEqual(result['completed_updates'], 3)
        self.assertIsNone(result['reference_failure'])
        self.assertTrue(result['matching_substep_counts'] and result['same_stop'])
        for name in ('outputs', 'gradients', 'training_loss'):
            self.assertEqual(result[name+'_max_abs_diff'], 0.)

    def test_parallel_resume_rejects_changed_stamp(self):
        import local_probe as q
        with tempfile.TemporaryDirectory() as d:
            path = Path(d)
            rows = q.run(path, workers=2, steps=1, repeats=1)
            self.assertEqual(len(rows), 6)
            self.assertTrue(all(r['status'] == 'ok' for r in rows))
            self.assertEqual(rows, q.run(path, workers=1, steps=1, repeats=1))
            with self.assertRaises(ValueError):
                q.run(path, workers=1, steps=2, repeats=1)
            report = json.loads((path/'report.json').read_text())
            self.assertNotIn('projection', report)
            file = path/'unit-monthly-ph-0.json'
            file.unlink()
            kept = {f: f.read_bytes() for f in path.glob('unit-*.json')}
            q.run(path, workers=1, steps=1, repeats=1)
            self.assertEqual(json.loads((path/'report.json').read_text())['new_units'], 1)
            self.assertEqual(len(kept), 5)
            self.assertTrue(all(f.read_bytes() == content for f, content in kept.items()))
            unit = json.loads(file.read_text())
            unit['result']['train_seconds'] = 0
            file.write_text(json.dumps(unit))
            with self.assertRaisesRegex(ValueError, 'checkpoint'):
                q.run(path, workers=1, steps=1, repeats=1)


if __name__ == '__main__':
    unittest.main()
