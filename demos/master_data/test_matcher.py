import unittest
from copy import deepcopy
from demo import feed, reference
from matcher import Catalogue, evaluate, key
from review import approve, suggest


class CatalogueTests(unittest.TestCase):
    def setUp(self):
        self.rows = list(reference())
        self.db = Catalogue(self.rows)
        self.addCleanup(self.db.close)

    def test_normalization(self):
        self.assertEqual(key(" PAD/a4 DÉMO"), key("démo pad Ａ４"))
        self.assertNotEqual(key("A4 A4"), key("A4"))

    def test_automatic(self):
        result = self.db.match("B5 ember PAD VEXLUNE")
        self.assertEqual(result.status, "auto")
        self.assertEqual(result.linked, "P0002")

    def test_ambiguous_never_links(self):
        result = self.db.match("Vexlune pad ember A4")
        self.assertIsNone(result.linked)
        self.assertEqual(set(result.candidates[:2]), {"P0000", "P9000"})
        self.assertIsNone(suggest(result, self.db)["choice"])

    def test_unsupported_format(self):
        self.assertIsNone(self.db.match("Mistruni journal plum A8").linked)

    def test_unseen_and_blank(self):
        for x in (" ", "Unlistedword", '"*//'):
            self.assertEqual(self.db.match(x).candidates, ())

    def test_bad_catalogue(self):
        self.assertRaises(ValueError, Catalogue, self.rows * 2)
        self.assertRaises(ValueError, Catalogue, [{"sku":"X","title":"  "}])

    def test_repeat_and_order(self):
        original = deepcopy(self.rows)
        review = self.db.match("Penvilx pad moss A5")
        other = Catalogue(self.rows[::-1])
        self.addCleanup(other.close)
        self.assertEqual(review, other.match("Penvilx pad moss A5"))
        self.assertEqual(self.rows, original)
        self.assertLessEqual(len(review.candidates), 3)

    def test_manual_choice_and_rejection(self):
        result = self.db.match("Penvilx pad moss A5")
        proposal = suggest(result, self.db)
        self.assertEqual(approve("R1", result, proposal, None)["status"], "unresolved")
        chosen = result.candidates[-1]
        self.assertEqual(approve("R1", result, proposal, chosen)["selected"], chosen)
        self.assertIsNone(result.linked)
        self.assertRaises(ValueError, approve, "R1", result, proposal, "GHOST")
        self.assertRaises(ValueError, approve, "R1", result, dict(proposal, choice="GHOST"), None)

    def test_known_denominators(self):
        rows = list(feed(11))
        scores = evaluate(self.db, rows)
        self.assertEqual(scores["known"], 9)
        self.assertEqual(scores["reviews"] + scores["automatic"], len(rows))
        self.assertEqual(scores["automatic"], scores["correct"] + scores["wrong"])
        self.assertIsNone(evaluate(self.db, [])["precision"])

    def test_no_false_success_on_absent_reference(self):
        row = {"title": self.rows[1]["title"], "gold": None}
        scores = evaluate(self.db, [row])
        self.assertEqual(scores["wrong"], 1)
        self.assertEqual(scores["precision"], 0)
        self.assertIsNone(scores["recall"])

    def test_generated_sample_is_stable(self):
        self.assertEqual(list(feed(200)), list(feed(200)))
        self.assertEqual(evaluate(self.db, feed(200)), evaluate(self.db, feed(200)))


if __name__ == "__main__":
    unittest.main()