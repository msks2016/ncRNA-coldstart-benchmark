import math
import unittest


def average_rank(target, scores):
    greater = sum(1 for s in scores if s > target)
    equal = sum(1 for s in scores if s == target)
    return greater + 1.0 + equal / 2.0


def chance_mrr(n):
    return math.fsum(1.0 / i for i in range(1, n + 1)) / n


class LinkMetricTests(unittest.TestCase):
    def test_average_rank_ties(self):
        self.assertEqual(average_rank(0.5, [0.9, 0.5, 0.5, 0.1]), 3.0)
        self.assertEqual(average_rank(0.9, [0.9, 0.5]), 1.5)
        self.assertEqual(average_rank(0.1, [0.9, 0.5]), 3.0)

    def test_chance_mrr_decreases_with_n(self):
        self.assertGreater(chance_mrr(10), chance_mrr(1000))
        self.assertAlmostEqual(chance_mrr(1), 1.0, places=6)


if __name__ == "__main__":
    unittest.main()
