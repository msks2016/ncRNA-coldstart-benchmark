import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from ncrna_bench.mesh import MeshTreeIndex


class MeshTreeTests(unittest.TestCase):
    def setUp(self):
        self.index = MeshTreeIndex({
            "D001": ["C08.381"],
            "D002": ["C08.381.540"],
            "D003": ["C08.381.540.123"],
            "D004": ["C04.588"],
        })

    def test_ancestor(self):
        self.assertTrue(self.index.is_ancestor("D001", "D002"))
        self.assertTrue(self.index.is_ancestor("D001", "D003"))
        self.assertFalse(self.index.is_ancestor("D002", "D001"))

    def test_related(self):
        self.assertTrue(self.index.related("D001", "D003"))
        self.assertTrue(self.index.related("D003", "D001"))
        self.assertFalse(self.index.related("D003", "D004"))

    def test_cancer(self):
        self.assertTrue(self.index.is_cancer("D004"))
        self.assertFalse(self.index.is_cancer("D003"))


if __name__ == "__main__":
    unittest.main()
