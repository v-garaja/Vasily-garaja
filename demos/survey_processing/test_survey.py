import unittest
from copy import deepcopy
from math import isclose
from survey import generate, rake, tabulate, TARGETS, OPTIONS, chart


class SurveyTest(unittest.TestCase):
    def setUp(self):
        self.rows = list(generate(120))

    def test_calibration(self):
        w, _, gap = rake(self.rows)
        self.assertLessEqual(gap, 1e-10)
        self.assertAlmostEqual(sum(w), 120)
        for k, margins in TARGETS.items():
            for value, target in margins.items():
                self.assertAlmostEqual(sum(a for a,r in zip(w,self.rows) if r[k]==value)/120, target)

    def test_repeated_id(self):
        with self.assertRaises(ValueError):
            tabulate(self.rows + self.rows[:1])

    def test_missing_group(self):
        with self.assertRaises(ValueError):
            rake([r for r in self.rows if r["area"] == "A"])

    def test_bad_margin_and_no_convergence(self):
        for kwargs in ({"targets":{"area":{"A":.2,"B":.7}}}, {"limit":0}):
            with self.assertRaises(ValueError):
                rake(self.rows, **kwargs)

    def test_skip(self):
        self.rows[0].update(visited="0", search="1")
        with self.assertRaises(ValueError):
            tabulate(self.rows)

    def test_empty(self):
        with self.assertRaises(ValueError):
            tabulate([])
        for r in self.rows:
            r.update(visited="0", search="", store="", friend="")
        with self.assertRaises(ValueError):
            tabulate(self.rows)

    def test_none_and_multiple(self):
        for i,r in enumerate(self.rows):
            r.update(visited="1", search=str(i%2), store=str(i%2), friend="0")
        summary, long, info = tabulate(self.rows)
        self.assertEqual(len(long), len(self.rows)*len(OPTIONS))
        self.assertEqual([r["raw_pct"] for r in summary], [50,50,0])
        self.assertEqual(info["eligible"],120)
        self.assertEqual(summary[0]["weighted_pct"],summary[1]["weighted_pct"])

    def test_pipeline_and_preservation(self):
        copy = deepcopy(self.rows)
        out = tabulate(self.rows)
        self.assertEqual(out, tabulate(list(generate(120))))
        self.assertEqual(self.rows,copy)
        self.assertEqual(len(out[1]),out[2]["eligible"]*3)
        self.assertIn("<svg", chart(out[0]))
        self.assertTrue(all(0 <= r["weighted_pct"] <= 100 for r in out[0]))

    def test_known_answers(self):
        rows = [dict(id=str(i), age=a, area=b, visited="1", search=str(int(a=="18-34")),
                     store="1", friend="0") for i,(a,b) in enumerate(
                     [(a,b) for a in TARGETS["age"] for b in TARGETS["area"]])]
        self.assertEqual([r["weighted_pct"] for r in tabulate(rows)[0]], [45,100,0])


if __name__ == "__main__":
    unittest.main()
