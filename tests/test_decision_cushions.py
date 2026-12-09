import json
import unittest

from corporate.decision_map import CACHE
from corporate.entry_price import build_entry_results
from investment.decision_cushions import decision_cushions
from investment.satellite import OBJECTIVE, run_comparison


class DecisionCushionsTests(unittest.TestCase):
    def test_frozen_mix_boundaries_and_cost_price_distances(self):
        portfolios = run_comparison("B", "base", "0", "5")["portfolios"]
        result = decision_cushions(portfolios, build_entry_results(), json.loads(CACHE.read_text()))
        for mode, expected_pp in (("DCF-implied", 0.3063), ("Historical", 0.1170)):
            with self.subTest(mode=mode):
                surplus, cut = result["returns"][mode]
                self.assertAlmostEqual(surplus * 100, expected_pp, places=4)
                mix = portfolios[mode]
                invested = sum(mix["weights"].values())
                self.assertAlmostEqual(mix["return"] - cut * invested, OBJECTIVE)
                self.assertLess(mix["return"] - (cut + 0.000001) * invested, OBJECTIVE)
        self.assertEqual(result["prices"]["hurdle"][0], 290.08)
        self.assertEqual(result["prices"]["optimizer"][0], 251.44)
        self.assertAlmostEqual(result["prices"]["hurdle"][1] * 100, 70.48, places=2)
        self.assertAlmostEqual(result["prices"]["optimizer"][1] * 100, 74.41, places=2)
        self.assertEqual(result["entry_cells"], [(0.19, 0.035)])
