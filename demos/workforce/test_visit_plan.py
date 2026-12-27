from dataclasses import replace
from itertools import product
from pathlib import Path
import tempfile
import unittest

from visit_plan import plan, read_plan, run


BASE = Path(__file__).parent
SAMPLE = BASE / "sample" / "plan.csv"


class FixedRouteTests(unittest.TestCase):
    def setUp(self):
        self.stops = list(read_plan(SAMPLE))
        self.rows = plan(self.stops)

    def test_reference_totals_and_changes(self):
        pairs = {r["route"]: (r["route_before"], r["route_after"]) for r in self.rows}
        self.assertEqual(pairs, {"A":(240,300), "B":(270,240), "C":(240,195), "D":(225,225)})
        self.assertEqual([(r["site"],r["visits_after"],r["minutes_after"])
                          for r in self.rows if r["delta_minutes"]],
                         [("K02",2,60), ("K04",3,50), ("K07",1,45)])

    def test_assignments_and_permissions(self):
        by_id = {s.site:s for s in self.stops}
        self.assertCountEqual([row["site"] for row in self.rows], by_id.keys())
        for row in self.rows:
            s = by_id[row["site"]]
            self.assertEqual(row["route"], s.route)
            n,t = row["visits_after"],row["minutes_after"]
            self.assertTrue(max(s.required,s.min_visits) <= n <= s.max_visits)
            self.assertTrue(s.min_minutes <= t <= s.max_minutes)
            self.assertEqual((t-s.min_minutes) % s.step,0)
            if s.locked:
                self.assertEqual((n,t),(s.visits,s.minutes))
            if row["status"] != "infeasible_keep_original":
                self.assertLessEqual(row["route_after"],s.budget)

    def test_mandatory_stop_blocks_overflow(self):
        blocked = [r for r in self.rows if r["route"]=="D"]
        self.assertEqual(len(blocked),2)
        self.assertTrue(all(r["status"]=="infeasible_keep_original" and not r["delta_minutes"]
                            for r in blocked))
        optional = replace(self.stops[-1],required=0)
        free = plan([self.stops[-2],optional])
        self.assertEqual((free[-1]["route_after"],free[-1]["status"]),(180,"below_target"))

    def test_partial_step_not_allowed(self):
        s = replace(self.stops[3], budget=179)
        self.assertEqual(plan([s])[0]["route_after"],165)

    def test_ties_prefer_no_change(self):
        first = replace(self.stops[1],budget=120,min_visits=0)
        second = replace(first,site="NEXT")
        self.assertTrue(all(r["delta_minutes"]==0 for r in plan([first,second])))

    def test_compare_small_exhaustive_search(self):
        for budget in (130,149,165,177,200,225):
            group = [replace(s,budget=budget,locked=0) for s in self.stops[3:5]]
            valid = [sum(n*t for n,t in combo) for combo in product(*(s.options() for s in group))]
            best = max((v for v in valid if v<=budget),default=None)
            actual = plan(group)[0]
            if best is None:
                self.assertEqual(actual["status"],"infeasible_keep_original")
            else:
                self.assertEqual(actual["route_after"],best)

    def test_order_does_not_change_results(self):
        self.assertEqual(self.rows,plan(reversed(self.stops)))

    def test_malformed_data(self):
        for group in [[], self.stops*2, [self.stops[0],replace(self.stops[1],budget=111)],
                      [replace(self.stops[1],step=0)], [replace(self.stops[1],minutes=-1)],
                      [replace(self.stops[1],min_visits=0,visits=0,required=1)]]:
            with self.assertRaises(ValueError):
                plan(group)

    def test_preserve_source(self):
        with self.assertRaises(ValueError):
            run(SAMPLE,SAMPLE)

    def test_saved_csv(self):
        source = SAMPLE.read_bytes()
        with tempfile.TemporaryDirectory() as folder:
            out = Path(folder)/"test.csv"
            run(SAMPLE,out)
            self.assertEqual(out.read_text(encoding="utf-8"),
                             (BASE/"results"/"plan.csv").read_text(encoding="utf-8"))
        self.assertEqual(SAMPLE.read_bytes(),source)


if __name__=="__main__":
    unittest.main()
