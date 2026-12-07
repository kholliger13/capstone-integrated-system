import unittest

from corporate import COST_project1_revised as model
from corporate.edition_b import load_edition_b
from corporate.reverse_dcf import edition_b_reverse_dcf


class ReverseDCFTests(unittest.TestCase):
    def test_both_edition_b_margins_match_frozen_price(self):
        rows = edition_b_reverse_dcf()["endpoints"]
        for allocation, expected in (("0", 0.1811628927), ("63", 0.1809509478)):
            with self.subTest(allocation=allocation):
                row = rows[allocation]
                self.assertEqual(row["status"], "solved")
                self.assertAlmostEqual(row["solution"], expected, places=9)
                self.assertAlmostEqual(row["matched_price"], row["target"], delta=0.000001)
                self.assertLess(row["lower_price"], row["target"])
                self.assertGreater(row["upper_price"], row["target"])

    def test_target_outside_margin_bracket_does_not_get_a_solution(self):
        decision, _, config = load_edition_b()
        row = model.reverse_margin(target=1, valuation_date=decision, config=config)
        self.assertEqual(row["status"], "unbracketed")
        self.assertIsNone(row["solution"])
