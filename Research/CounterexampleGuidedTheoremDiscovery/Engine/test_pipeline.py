from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest

from carrier import bind as carrier
from euler_return import bind as euler_return
from frontier import extract
from impact import evaluate
from v22 import import_open

HERE = Path(__file__).resolve().parents[1]
ROOT = HERE.parents[1]


class ImpactTest(unittest.TestCase):
    def test_aggregates_by_key_and_does_not_treat_candidate_as_prune(self):
        rows = [{"key": key, "id": name, "status": "OPEN", "arithmetic": {"required_returns": [[3, 1]]}}
                for key, name in [([19, 30], "A"), ([19, 30], "B"), ([3, 12], "C")]]
        candidate = {"candidates": [{"family": "speculative", "frontier": {"id": "C"}}]}
        result = evaluate(rows, candidate, checked_exclusions={"one": ["A"]}, holdout=[(3, 12)])
        self.assertEqual(result["variants"]["one"]["V"], {"numerator": 1, "denominator": 4})
        self.assertEqual(result["candidate_exclusions_counted"], 0)
        self.assertEqual(result["split_by_arithmetic_key"]["3,12"], "holdout")
        with self.assertRaises(ValueError):
            evaluate(rows, candidate, checked_exclusions={"one": ["unseen"]})


class RuleIntegrationTests(unittest.TestCase):
    def test_exact_binding_without_parent_or_global_closure(self):
        rows = extract(ROOT)
        exact = euler_return(rows)
        matched = exact["matched_open_rows"]
        self.assertEqual({m["h"] for m in matched}, {4, 6, 8, 10, 14, 22})
        self.assertEqual(len(matched), 6)
        self.assertTrue(all(m["whole_exponent_scope"] for m in matched))
        self.assertFalse(exact["certificate"]["whole_keys_closed"])
        constraint = carrier(rows)
        self.assertIn("19x30:second_cell:18:1", constraint["applicable_open_ids"])
        self.assertEqual(constraint["closed_ids"], [])
        malformed = [dict(row, arithmetic={}) for row in rows if row["id"] == matched[0]["id"]]
        self.assertEqual(euler_return(malformed)["matched_open_rows"], [])


class V22Tests(unittest.TestCase):
    def test_open_state_origin_and_arithmetic(self):
        with TemporaryDirectory() as tmp:
            seed, tree = Path(tmp) / "seed.txt", Path(tmp) / "tree.txt"
            seed.write_text("V22SEED1\nbound 2400\nexact 19 30\n", encoding="ascii")
            tree.write_text("V22CERT1\nopen\n", encoding="ascii")
            rows = import_open(ROOT, seed, tree, (19, 30))
            self.assertEqual(len(rows), 1)
            self.assertEqual(rows[0]["arithmetic"]["required_returns"], [[19, 30]])
            self.assertEqual(rows[0]["semantic_class"], "search_unresolved")
            self.assertEqual(rows[0]["replay"]["node_ordinal"], 1)
            with self.assertRaises(ValueError):
                import_open(ROOT, seed, tree, (19, 18))
            tree.write_text("V22CERT1\nopen\nopen\n", encoding="ascii")
            with self.assertRaises(subprocess.CalledProcessError):
                import_open(ROOT, seed, tree, (19, 30))

    def test_proved_archive_does_not_export_open_leaves(self):
        path = ROOT / "Research/ProofTreeV22/Certificates"
        rows = import_open(ROOT, path / "Seven4228H166Seed.txt", path / "Seven4228H166Compact.txt", (7, 12))
        self.assertEqual(rows, [])


if __name__ == "__main__":
    unittest.main()
