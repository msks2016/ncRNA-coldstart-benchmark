import sys
import unittest
from collections import defaultdict
from pathlib import Path
from tempfile import TemporaryDirectory

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from ncrna_bench.demo import generate_demo
from ncrna_bench.io import read_csv
from ncrna_bench.splits import make_splits


class SplitTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = TemporaryDirectory()
        paths = generate_demo(cls.tmp.name)
        cls.rows = read_csv(paths["associations"])
        cls.entities = read_csv(paths["entities"])

    @classmethod
    def tearDownClass(cls):
        cls.tmp.cleanup()

    def _parts(self, assignments):
        out = defaultdict(lambda: defaultdict(list))
        for row in assignments:
            out[(int(row["repeat"]), int(row["fold"]))][row["partition"]].append(row)
        return out

    def test_disease_heldout_disjoint(self):
        assignments, manifest = make_splits(
            self.rows, self.entities, strategy="disease_heldout", k=4, repeats=2, seed=11
        )
        self.assertEqual(len(assignments), len(self.rows) * 4 * 2)
        self.assertEqual(manifest["n_unique_pairs"], len(self.rows))
        for parts in self._parts(assignments).values():
            train = {r["disease_id"] for r in parts["train"]}
            test = {r["disease_id"] for r in parts["test"]}
            val = {r["disease_id"] for r in parts["val"]}
            self.assertFalse(train & test)
            self.assertFalse(train & val)
            self.assertTrue(test and val and train)

    def test_family_heldout_disjoint(self):
        assignments, _ = make_splits(
            self.rows, self.entities, strategy="family_heldout", k=4, repeats=1, seed=12
        )
        for parts in self._parts(assignments).values():
            train = {r.get("heldout_family") for r in parts["train"]}
            test = {r.get("heldout_family") for r in parts["test"]}
            self.assertFalse(train & test)

    def test_cancer_closure(self):
        assignments, _ = make_splits(
            self.rows, self.entities, strategy="cancer_heldout", k=3, repeats=1, seed=13
        )
        for parts in self._parts(assignments).values():
            train_diseases = {r["disease_id"] for r in parts["train"]}
            test_diseases = {r["disease_id"] for r in parts["test"]}
            self.assertTrue(test_diseases)
            self.assertFalse(train_diseases & test_diseases)
            # DOID:1006 is a non-cancer ancestor of the demo cancers.
            self.assertNotIn("DOID:1006", train_diseases)
            for row in parts["train"]:
                self.assertEqual(row["disease_is_cancer"], "false")

    def test_temporal_ordering(self):
        assignments, _ = make_splits(
            self.rows, self.entities, strategy="temporal", cutoffs=[2016], gap=2, repeats=1
        )
        for parts in self._parts(assignments).values():
            self.assertTrue(all(int(r["year"]) <= 2014 for r in parts["train"]))
            self.assertTrue(all(2014 < int(r["year"]) <= 2016 for r in parts["val"]))
            self.assertTrue(all(int(r["year"]) > 2016 for r in parts["test"]))

    def test_degree_matched_disjoint(self):
        assignments, _ = make_splits(
            self.rows, self.entities, strategy="degree_matched", entity_type="ncrna",
            k=4, repeats=1, seed=14
        )
        for parts in self._parts(assignments).values():
            train = {r["ncrna_id"] for r in parts["train"]}
            test = {r["ncrna_id"] for r in parts["test"]}
            self.assertFalse(train & test)

    def test_disease_closure_heldout(self):
        assignments, _ = make_splits(
            self.rows, self.entities, strategy="disease_closure_heldout",
            ontology="doid", k=3, repeats=1, seed=16
        )
        for parts in self._parts(assignments).values():
            test = {r["disease_id"] for r in parts["test"]}
            train = {r["disease_id"] for r in parts.get("train", [])}
            ancestors = {}
            for row in parts.get("train", []) + parts.get("test", []):
                ancestors.setdefault(row["disease_id"], set()).update(
                    x for x in row.get("disease_ancestors", "").split(";") if x
                )
            for a in test:
                for b in train:
                    self.assertFalse(a in ancestors.get(b, set()) or b in ancestors.get(a, set()))

    def test_random_reassigns_every_pair_once(self):
        assignments, _ = make_splits(
            self.rows, self.entities, strategy="random", repeats=3, seed=15
        )
        for repeat in range(3):
            rows = [r for r in assignments if int(r["repeat"]) == repeat]
            self.assertEqual(len(rows), len(self.rows))
            self.assertEqual(
                sorted((r["ncrna_id"], r["disease_id"]) for r in rows),
                sorted((r["ncrna_id"], r["disease_id"]) for r in self.rows),
            )
            self.assertEqual({r["partition"] for r in rows}, {"train", "val", "test"})


if __name__ == "__main__":
    unittest.main()
