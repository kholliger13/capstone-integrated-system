import json
import unittest

from investment.valuation_handoff import HANDOFF
from tools.attribution_a_to_b import attribute


class AttributionTests(unittest.TestCase):
    def test_marginals_sum_to_totals_and_reproduce_editions(self):
        result = attribute()
        self.assertEqual(len(result["orders"]), 24)
        self.assertEqual(len({row["order"] for row in result["orders"]}), 24)
        frozen = json.loads(HANDOFF.read_text())["editions"]
        for label, edition in (("before", "A"), ("after", "B")):
            base = frozen[edition]["scenarios"]["base"]["0"]
            self.assertAlmostEqual(result[label]["value"], base["value_per_share"], places=9)
            self.assertAlmostEqual(result[label]["compound"], base["implied_annual_returns"]["5"], places=12)
        for metric in ("value", "compound"):
            delta = result["after"][metric] - result["before"][metric]
            self.assertAlmostEqual(sum(row[metric] for row in result["parts"].values()), delta)
            for row in result["orders"]:
                self.assertAlmostEqual(sum(part[metric] for part in row["marginals"].values()), delta)
