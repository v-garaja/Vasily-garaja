"""Independent tests for the synthetic month-window exercise."""
from copy import deepcopy
import json
import unittest

from review_window import EXAMPLES, classify


class WindowTests(unittest.TestCase):
    def setUp(self):
        self.data = json.loads((EXAMPLES / "window_input.json").read_text(encoding="utf-8"))

    def test_snapshot_and_partition(self):
        result = classify(self.data)
        self.assertEqual(result, json.loads((EXAMPLES / "window_output.json").read_text(encoding="utf-8")))
        seen = [item["sku"] for k in ("new", "historical", "uncertain") for item in result[k]]
        self.assertEqual(len(seen), len(set(seen)))
        self.assertEqual(len(seen), result["active_skus"])
        self.assertNotIn("P0006", seen)  # Only after the window.
        self.assertNotIn("P0007", seen)  # Only before the window.

    def test_inclusive_boundaries_with_empty_month(self):
        self.data["months"]["2026-02"] = []
        out = classify(self.data)
        self.assertEqual([x["sku"] for x in out["new"]], ["P0003", "P0004", "P0005"])
        self.assertFalse(out["missing_months"])
        self.assertFalse(out["uncertain"])

    def test_incomplete_prehistory(self):
        self.data["starts_at_launch"] = False
        out = classify(self.data)
        self.assertEqual([len(out[k]) for k in ("new", "historical", "uncertain")], [0, 2, 3])

    def test_gap_before_window_and_positive_evidence(self):
        self.data["archive_start"] = "2025-10"
        out = classify(self.data)
        self.assertEqual(out["missing_months"], ["2025-10", "2026-02"])
        self.assertFalse(out["new"])
        self.assertEqual(len(out["historical"]), 2)

    def test_single_month_after_year_change(self):
        self.data["requested"] = self.data["applied"] = ["2026-01", "2026-01"]
        out = classify(self.data)
        self.assertEqual([x["sku"] for x in out["new"]], ["P0004"])
        self.assertEqual(out["historical"][0]["first_observed"], "2025-12")
        self.assertEqual(out["missing_months"], [])

    def test_filter_must_be_confirmed(self):
        for state in (None, [], ["2025-12", "2026-01"]):
            self.data["applied"] = state
            with self.assertRaisesRegex(ValueError, "Confirm"):
                classify(self.data)

    def test_malformed_and_reversed_periods(self):
        for start in ("2025-13", "2025-2", "0000-01", "2026-04", "2025-10"):
            self.data["requested"] = self.data["applied"] = [start, "2026-03"]
            self.assertRaises(ValueError, classify, self.data)

    def test_no_observations(self):
        self.data["months"] = {}
        out = classify(self.data)
        self.assertEqual(out["active_skus"], 0)
        self.assertEqual(len(out["missing_months"]), 5)

    def test_order_and_data_preservation(self):
        saved = deepcopy(self.data)
        a = classify(self.data)
        self.assertEqual(self.data, saved)
        self.data["months"] = dict(reversed(list(self.data["months"].items())))
        self.assertEqual(a, classify(self.data))

    def test_blank_sku_rejected(self):
        self.data["months"]["2026-01"].append(" ")
        self.assertRaises(ValueError, classify, self.data)


if __name__ == "__main__":
    unittest.main()
