from dataclasses import replace
from pathlib import Path
import tempfile
import unittest
from xml.etree import ElementTree as ET

from planner import Visit, export, figure, load, plan, within

BASE = Path(__file__).parent
SAMPLE = BASE / "sample" / "visits.csv"


class PlannerTest(unittest.TestCase):
    def setUp(self):
        self.items = list(load(SAMPLE))
        self.output = plan(self.items)

    def test_sample(self):
        report = self.output
        self.assertEqual((report["within_before"],report["within_after"],report["moves"]), (2,6,2))
        self.assertEqual([x["route"] for x in report["routes"] if x["review"]], ["R7","R8"])

    def test_lock_and_permissions(self):
        by_id = {v.visit: v for v in self.items}
        for row in self.output["assignments"]:
            v = by_id[row["visit"]]
            self.assertIn(row["to_route"], v.eligible)
            if v.locked:
                self.assertEqual(v.owner,row["to_route"])

    def test_preservation(self):
        rows = self.output["assignments"]
        self.assertCountEqual([(r["visit"],r["minutes"]) for r in rows],
                              [(v.visit,v.minutes) for v in self.items])
        self.assertEqual(sum(r["after"] for r in self.output["routes"]), 2880)
        self.assertEqual(self.output["total_minutes"], sum(v.minutes for v in self.items))

    def test_bounds(self):
        self.assertEqual([within(i, 360) for i in [323,324,396,397]], [False,True,True,False])

    def test_order_independent(self):
        self.assertEqual(self.output,plan(reversed(self.items)))

    def test_tie_break(self):
        a = Visit("x","A",60,False,("C","B","A"))
        rest = [Visit(k,k,minutes,True,(k,)) for k,minutes in [("A",360),("B",300),("C",300)]]
        self.assertEqual(plan([a,*rest])["assignments"][-1]["to_route"],"B")

    def test_unavailable_move(self):
        locked = [replace(v,locked=True) for v in self.items]
        self.assertEqual(plan(locked)["moves"],0)

    def test_bad_rows(self):
        for bad in [dict(owner="unknown"),dict(minutes=0),dict(minutes=-4),
                    dict(eligible=("R1","absent")),dict(visit="=1+2"),dict(locked="no")]:
            with self.subTest(bad=bad), self.assertRaises(ValueError):
                plan([replace(self.items[0],**bad), *self.items[1:]])

    def test_empty_duplicate_and_bad_target(self):
        for data, target in [([],360),(self.items*2,360),(self.items,0)]:
            with self.assertRaises(ValueError):
                plan(data,target)

    def test_export_and_reproduction(self):
        original = SAMPLE.read_bytes()
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp)
            export(self.output,out)
            ET.fromstring(figure(self.output))
            for name in ["assignments.csv","routes.csv","summary.json","workload.svg"]:
                self.assertEqual((out / name).read_text(encoding="utf-8"),
                                 (BASE/"results"/name).read_text(encoding="utf-8"))
        self.assertEqual(SAMPLE.read_bytes(),original)

    def test_csv_schema(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp)/"bad.csv"
            for body in ["id,minutes\nA,50", "visit,owner,minutes,locked,eligible\nA,R1,5,?,R1"]:
                path.write_text(body,encoding="utf-8")
                with self.assertRaises(ValueError):
                    list(load(path))


if __name__ == "__main__":
    unittest.main()
