import csv
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

import visit_lists as visits


class VisitTests(unittest.TestCase):
    def setUp(self):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.master = self.root / "master.csv"
        self.replies = self.root / "replies"
        self.replies.mkdir()
        self.output = self.root / "result"
        self.row = ("P001", "Blue", "V1", "2032-03-01")

    @staticmethod
    def rows(path):
        with path.open(encoding="utf-8", newline="") as stream:
            return list(csv.DictReader(stream))

    def test_end_to_end_and_preservation(self):
        fixture = Path(visits.__file__).resolve().with_name("visits")
        snapshots = {p: p.read_bytes() for p in fixture.rglob("*.csv")}
        stats = visits.demo(self.output)
        self.assertEqual(stats, dict(changed=3, unchanged=1, pending=2, conflict=1, blocked=3))
        self.assertEqual(snapshots, {p: p.read_bytes() for p in fixture.rglob("*.csv")})
        initial = self.rows(fixture / "plan.csv")
        result = self.rows(self.output / "result" / "plan.csv")
        self.assertEqual(initial, [{k: row[k] for k in visits.MASTER} for row in result])
        for team in visits.TEAMS:
            forms = self.rows(self.output / "forms" / f"{team}.csv")
            self.assertEqual([r["site"] for r in forms], [r["site"] for r in initial if r["team"] == team])
            self.assertTrue(all(not r["requested"] for r in forms))
        changes = {r["site"]: r["final"] for r in result if r["planned"] != r["final"]}
        self.assertEqual(changes, {"P001": "2031-04-14", "P006": "2031-04-15", "P009": "2031-04-20"})
        issues = self.rows(self.output / "result" / "issues.csv")
        self.assertEqual({r["reason"] for r in issues}, {"stale", "wrong_team", "invalid_date", "unknown_site"})
        conflicts = self.rows(self.output / "result" / "conflicts.csv")
        self.assertEqual([r["requested"] for r in conflicts], ["2031-04-08", "2031-04-09"])

    def test_reproducibility(self):
        visits.demo(self.root / "first")
        visits.demo(self.root / "second")
        for path in (self.root / "first").rglob("*.csv"):
            self.assertEqual(path.read_bytes(), (self.root / "second" / path.relative_to(self.root / "first")).read_bytes())

    def test_empty_inbox_preserves_plan(self):
        visits.write(self.master, visits.MASTER, [self.row])
        self.assertEqual(visits.merge(self.master, self.replies, self.output), {"pending": 1})
        self.assertEqual(self.rows(self.output / "plan.csv")[0]["final"], self.row[-1])

    def test_block_altered_original(self):
        visits.write(self.master, visits.MASTER, [self.row])
        visits.write(self.replies / "Blue.csv", visits.SHEET, [
            ("P001", "V1", "2032-03-01", "2032-03-02"),
            ("P001", "V1", "2032-03-07", "2032-03-03")])
        self.assertEqual(visits.merge(self.master, self.replies, self.output), {"blocked": 1})
        self.assertEqual(self.rows(self.output / "issues.csv")[0]["reason"], "altered_plan")

    def test_duplicate_master_rejected(self):
        visits.write(self.master, visits.MASTER, [self.row] * 2)
        with self.assertRaises(ValueError):
            visits.distribute(self.master, self.output)
        self.assertFalse(self.output.exists())

    def test_strict_dates(self):
        self.assertTrue(visits.valid_day("2032-02-29"))
        for day in ("2031-02-29", "2032-04-31", "20320401", "=1+1", "1.2"):
            self.assertFalse(visits.valid_day(day))

    def test_malformed_header_produces_no_result(self):
        visits.write(self.master, visits.MASTER, [self.row])
        visits.write(self.replies / "Blue.csv", visits.SHEET[:-1], [])
        with self.assertRaises(ValueError):
            visits.merge(self.master, self.replies, self.output)
        self.assertFalse(self.output.exists())

    def test_existing_folder_not_overwritten(self):
        visits.write(self.master, visits.MASTER, [self.row])
        visits.merge(self.master, self.replies, self.output)
        with self.assertRaises(FileExistsError):
            visits.merge(self.master, self.replies, self.output)


if __name__ == "__main__":
    unittest.main()
