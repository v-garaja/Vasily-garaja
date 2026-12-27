from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from reconcile import FORM, ISSUE, LEDGER, MASTER, generate, quantity, reconcile, read_table, split, write_table


class TestCounts(unittest.TestCase):
    def setUp(self):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.master = self.root / "source.csv"
        self.row = ("I000001", "Amber", "R2", 3)
        self.inbox = self.root / "inbox"
        self.inbox.mkdir()
        self.dest = self.root / "results"

    def run_batch(self, changes=(), zone="Amber"):
        write_table(self.master, MASTER, [self.row])
        write_table(self.inbox / f"{zone}.csv", FORM, changes)
        reconcile(self.master, self.inbox, self.dest)
        return next(read_table(self.dest / "ledger.csv", LEDGER))[1]

    def test_quantity(self):
        for value in ("0", "99999"):
            self.assertEqual(quantity(value), int(value))
        for value in ("100000", "-1", "3.0", "NaN", "1e2", "=1+1", " 7", "١"):
            with self.subTest(value=value), self.assertRaises(ValueError):
                quantity(value)

    def test_missing_is_not_zero(self):
        row = self.run_batch([("I000001", "R2", "")])
        self.assertEqual((row["state"], row["final"]), ("pending", "3"))

    def test_zero_on_boundary(self):
        row = self.run_batch([("I000001", "R2", 0)])
        self.assertEqual((row["state"], row["delta"]), ("accepted", "-3"))

    def test_variance(self):
        row = self.run_batch([("I000001", "R2", 7)])
        self.assertEqual((row["state"], row["final"]), ("review", "3"))

    def test_stale_blocks_current(self):
        row = self.run_batch([("I000001", "R2", 2), ("I000001", "R1", 1)])
        self.assertEqual((row["state"], row["final"]), ("invalid", "3"))

    def test_wrong_team(self):
        row = self.run_batch([("I000001", "R2", 4)], "Birch")
        self.assertEqual(row["state"], "invalid")

    def test_conflict(self):
        row = self.run_batch([("I000001", "R2", 1), ("I000001", "R2", 2)])
        self.assertEqual((row["state"], row["final"]), ("conflict", "3"))

    def test_duplicate_answers(self):
        row = self.run_batch([("I000001", "R2", 1)] * 2)
        self.assertEqual((row["state"], row["final"]), ("accepted", "1"))

    def test_unsafe_input_is_not_echoed(self):
        row = self.run_batch([("=1+1", "R2", 3), ("I000001", "R2", "=1+1")])
        self.assertEqual(row["state"], "invalid")
        self.assertEqual([r["reason"] for _, r in read_table(self.dest / "issues.csv", ISSUE)],
                         ["unknown_item", "invalid_count"])
        for f in self.dest.iterdir():
            self.assertNotIn("=1+1", f.read_text(encoding="utf-8"))

    def test_bad_header(self):
        write_table(self.master, MASTER, [self.row])
        write_table(self.inbox / "Amber.csv", FORM[::-1], [])
        with self.assertRaises(ValueError):
            reconcile(self.master, self.inbox, self.dest)
        self.assertFalse(self.dest.exists())

    def test_duplicated_master(self):
        write_table(self.master, MASTER, [self.row, self.row])
        with self.assertRaises(ValueError):
            split(self.master, self.dest)
        self.assertFalse(self.dest.exists())

    def test_keep_existing_results(self):
        self.run_batch()
        with self.assertRaises(FileExistsError):
            reconcile(self.master, self.inbox, self.dest)

    def test_full_example_determinism(self):
        first, second = self.root / "a", self.root / "b"
        self.assertEqual(generate(first), {"accepted": 96, "conflict": 6, "invalid": 6, "pending": 6, "review": 6})
        generate(second)
        for f in first.rglob("*.csv"):
            self.assertEqual(f.read_bytes(), (second / f.relative_to(first)).read_bytes())
        base = {r["item"]: r for _, r in read_table(first / "master.csv", MASTER)}
        forms = [r["item"] for f in (first / "forms").glob("*.csv") for _, r in read_table(f, FORM)]
        self.assertEqual(sorted(forms), sorted(base))
        rows = [r for _, r in read_table(first / "result" / "ledger.csv", LEDGER)]
        self.assertEqual([r["item"] for r in rows], list(base))
        for row in rows:
            self.assertEqual(row["expected"], base[row["item"]]["expected"])
            if row["state"] != "accepted":
                self.assertEqual(row["final"], row["expected"])

    def test_master_is_unchanged(self):
        write_table(self.master, MASTER, [self.row])
        raw = self.master.read_bytes()
        split(self.master, self.root / "forms")
        reconcile(self.master, self.inbox, self.dest)
        self.assertEqual(self.master.read_bytes(), raw)


if __name__ == "__main__":
    unittest.main()
