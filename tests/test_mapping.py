import csv
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
MAPPING = ROOT / "data/interim/disease_mapping_v0.csv"
MAPPING_V2 = ROOT / "data/interim/disease_mapping_v0.2.csv"


def read_csv(path):
    with open(path, encoding="utf-8-sig", newline="") as handle:
        return list(csv.DictReader(handle))


class MappingTableTests(unittest.TestCase):
    @unittest.skipUnless(MAPPING.exists(), "generated mapping table not present")
    def test_final_name_only_with_final_doid(self):
        rows = read_csv(MAPPING)
        bad = [row for row in rows if row["final_name"].strip() and not row["final_doid"].strip()]
        self.assertEqual(len(bad), 0, str(bad[:3]))

    @unittest.skipUnless(MAPPING.exists(), "generated mapping table not present")
    def test_concept_id_is_never_empty(self):
        rows = read_csv(MAPPING)
        self.assertTrue(all(row["concept_id"].strip() for row in rows))

    @unittest.skipUnless(MAPPING.exists(), "generated mapping table not present")
    def test_cross_source_concept_unification(self):
        rows = {row["raw_disease_name"].lower(): row for row in read_csv(MAPPING)}
        pairs = [
            ("gastric cancer", "stomach neoplasms"),
            ("hepatocellular carcinoma", "carcinoma, hepatocellular"),
            ("breast cancer", "breast neoplasms"),
            ("colorectal cancer", "colorectal neoplasms"),
            ("non-small cell lung cancer", "carcinoma, non-small-cell lung"),
        ]
        for left, right in pairs:
            self.assertIn(left, rows)
            self.assertIn(right, rows)
            self.assertEqual(rows[left]["concept_id"], rows[right]["concept_id"], (left, right))

    @unittest.skipUnless(MAPPING_V2.exists(), "v0.2 mapping not present")
    def test_v02_final_name_only_with_final_doid(self):
        rows = read_csv(MAPPING_V2)
        bad = [row for row in rows if row["final_name"].strip() and not row["final_doid"].strip()]
        self.assertEqual(len(bad), 0, str(bad[:3]))
        self.assertTrue(all(row["concept_id"].strip() for row in rows))


if __name__ == "__main__":
    unittest.main()
