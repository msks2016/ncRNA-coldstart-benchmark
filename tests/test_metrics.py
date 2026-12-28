import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from ncrna_bench.metrics import (
    average_precision,
    bootstrap_ci,
    hits_at_k,
    macro_auroc,
    mrr,
    paired_bootstrap_diff,
    roc_auc,
)


class MetricTests(unittest.TestCase):
    def test_auc(self):
        y = [1, 0, 1, 0]
        s = [0.9, 0.8, 0.7, 0.1]
        self.assertAlmostEqual(roc_auc(y, s), 0.75, places=6)
        self.assertAlmostEqual(roc_auc([1, 0], [0.5, 0.5]), 0.5, places=6)
        self.assertIsNone(roc_auc([1, 1], [0.9, 0.8]))

    def test_average_precision(self):
        y = [1, 0, 1, 0]
        s = [0.9, 0.8, 0.7, 0.1]
        self.assertAlmostEqual(average_precision(y, s), (1.0 + 2.0 / 3.0) / 2.0, places=6)

    def test_hits_and_mrr(self):
        y = [1, 0, 1, 0]
        s = [0.9, 0.8, 0.7, 0.1]
        self.assertEqual(hits_at_k(y, s, 2), 1.0)
        self.assertEqual(hits_at_k(y, s, 1), 1.0)
        self.assertAlmostEqual(mrr(y, s), 1.0)
        self.assertEqual(hits_at_k([0, 0], [0.9, 0.8], 1), None)

    def test_macro(self):
        groups = {
            "a": ([1, 0], [0.9, 0.1]),
            "b": ([1, 0], [0.7, 0.8]),
        }
        value, per = macro_auroc(groups)
        self.assertAlmostEqual(value, 0.5, places=6)
        self.assertEqual(set(per), {"a", "b"})

    def test_bootstrap(self):
        ci = bootstrap_ci([1, 2, 3, 4, 5], n_boot=200, seed=1)
        self.assertIsNotNone(ci)
        self.assertLess(ci[0], ci[1])
        diff = paired_bootstrap_diff([1, 2, 3], [0, 0, 0], n_boot=200, seed=1)
        self.assertGreater(diff["mean_diff"], 0)


if __name__ == "__main__":
    unittest.main()
