import sys
import unittest
from collections import defaultdict
from pathlib import Path
from tempfile import TemporaryDirectory

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from ncrna_bench.audit import audit_assignments
from ncrna_bench.demo import generate_demo
from ncrna_bench.io import read_csv
from ncrna_bench.splits import make_splits


class AuditTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = TemporaryDirectory()
        paths = generate_demo(cls.tmp.name)
        cls.rows = read_csv(paths["associations"])
        cls.entities = read_csv(paths["entities"])

    @classmethod
    def tearDownClass(cls):
        cls.tmp.cleanup()

    def test_clean_disease_split_passes(self):
        assignments, _ = make_splits(
            self.rows, self.entities, strategy="disease_heldout", k=4, repeats=1, seed=21
        )
        report = audit_assignments(
            assignments, "disease_heldout", self.entities,
            min_test_positives=10, min_test_diseases=3
        )
        self.assertTrue(report["passed"], report["checks"])

    def test_entity_leak_is_caught(self):
        assignments, _ = make_splits(
            self.rows, self.entities, strategy="disease_heldout", k=4, repeats=1, seed=22
        )
        parts = defaultdict(lambda: defaultdict(list))
        for row in assignments:
            parts[(row["repeat"], row["fold"])][row["partition"]].append(row)
        key = next(iter(parts))
        test_row = parts[key]["test"][0]
        # A new pair using a test disease, placed in train.
        leaked = dict(test_row)
        leaked["ncrna_id"] = "LEAKED_NCRNA"
        leaked["partition"] = "train"
        assignments.append(leaked)
        report = audit_assignments(
            assignments, "disease_heldout", self.entities,
            min_test_positives=10, min_test_diseases=3
        )
        self.assertFalse(report["passed"])
        self.assertTrue(any(c["id"] == "A2" and c["status"] == "fail" for c in report["checks"]))

    def test_cancer_ontology_leak_is_caught(self):
        assignments, _ = make_splits(
            self.rows, self.entities, strategy="cancer_heldout", k=3, repeats=1, seed=23
        )
        parts = defaultdict(lambda: defaultdict(list))
        for row in assignments:
            parts[(row["repeat"], row["fold"])][row["partition"]].append(row)
        key = next(iter(parts))
        test_row = parts[key]["test"][0]
        leaked = dict(test_row)
        leaked["disease_id"] = "DOID:1006"  # non-cancer ancestor of demo cancers
        leaked["disease_is_cancer"] = "false"
        leaked["disease_ancestors"] = ""
        leaked["partition"] = "train"
        assignments.append(leaked)
        report = audit_assignments(
            assignments, "cancer_heldout", self.entities,
            min_test_positives=5, min_test_diseases=2
        )
        self.assertFalse(report["passed"])
        self.assertTrue(any(c["id"] == "A6" and c["status"] == "fail" for c in report["checks"]))

    def test_ontology_closure_leak_is_caught(self):
        assignments, _ = make_splits(
            self.rows, self.entities, strategy="disease_closure_heldout",
            ontology="doid", k=3, repeats=1, seed=24
        )
        parts = defaultdict(lambda: defaultdict(list))
        for row in assignments:
            parts[(row["repeat"], row["fold"])][row["partition"]].append(row)
        key = next(iter(parts))
        test_row = next(
            row for row in parts[key]["test"]
            if row.get("disease_ancestors", "").strip()
        )
        ancestor = test_row["disease_ancestors"].split(";")[0]
        leaked = dict(test_row)
        leaked["disease_id"] = ancestor
        leaked["partition"] = "train"
        leaked["disease_ancestors"] = ""
        assignments.append(leaked)
        report = audit_assignments(
            assignments, "disease_closure_heldout", self.entities,
            ontology="doid", min_test_positives=1, min_test_diseases=1
        )
        self.assertFalse(report["passed"])
        self.assertTrue(any(c["id"] == "A6b" and c["status"] == "fail" for c in report["checks"]))

    def test_temporal_future_leak_is_caught(self):
        assignments, _ = make_splits(
            self.rows, self.entities, strategy="temporal", cutoffs=[2016], gap=2, repeats=1
        )
        leaked = dict(assignments[0])
        leaked["partition"] = "train"
        leaked["year"] = 2022
        assignments.append(leaked)
        report = audit_assignments(
            assignments, "temporal", self.entities, cutoff=2016, gap=2,
            min_test_positives=1, min_test_diseases=1
        )
        self.assertFalse(report["passed"])


if __name__ == "__main__":
    unittest.main()
