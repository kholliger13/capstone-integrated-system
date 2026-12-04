import json
import unittest
from datetime import date, timedelta

from corporate import COST_project1_revised as model
from corporate.edition_b import load_edition_b
from corporate.valuation_output import OUTPUT, build_output


class EditionBTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.decision, cls.price_date, cls.config = load_edition_b()
        cls.scenarios = model.run_scenarios(cls.decision, model_config=cls.config)

    def test_opening_balance_sheet_balances(self):
        self.assertEqual(model.opening_reconciliation(config=self.config)["balance_gap"], 0)
        self.assertEqual(self.config.opening["assets"], 89045)
        for record in self.scenarios.values():
            for endpoint in record["allocation_endpoints"].values():
                self.assertAlmostEqual(endpoint["statements"][0]["balance_gap"], 0, places=8)

    def test_net_income_reconciles_every_year(self):
        for case, record in self.scenarios.items():
            for allocation, endpoint in record["allocation_endpoints"].items():
                for row in endpoint["statements"]:
                    with self.subTest(case=case, allocation=allocation, year=row["year"]):
                        self.assertAlmostEqual(
                            row["pretax"] - row["tax"],
                            row["cfo"] - row["da"] + row["delta_wc"],
                            places=8,
                        )

    def test_no_fy2026_cash_flow_is_discounted(self):
        for record in self.scenarios.values():
            for endpoint in record["allocation_endpoints"].values():
                flows = endpoint["valuation"]["explicit_cashflows"]
                self.assertEqual([row["year"] for row in flows], list(range(2027, 2032)))
                self.assertTrue(all(row["discount_years"] > 0 for row in flows))

    def test_decision_date_inside_fy2027_stub(self):
        end = model.fiscal_year_end(2027)
        self.assertEqual(self.decision, date(2026, 10, 29))
        self.assertEqual(self.price_date, date(2026, 10, 28))
        self.assertLessEqual(self.config.base_date, self.decision)
        self.assertLess(self.decision, end)
        valuation = self.scenarios["base"]["allocation_endpoints"]["0"]["valuation"]
        self.assertAlmostEqual(valuation["elapsed_fraction"], 60 / 364)
        first_flow = valuation["explicit_cashflows"][0]
        self.assertAlmostEqual(first_flow["included_fcff"], first_flow["full_year_fcff"] * (304 / 364))
        for invalid in (self.config.base_date - timedelta(days=1), end):
            with self.assertRaisesRegex(ValueError, "Stub valuation date"):
                model.dcf(wacc=valuation["wacc"], valuation_date=invalid, config=self.config)

    def test_handoff_matches_both_editions(self):
        self.assertEqual(json.loads(OUTPUT.read_text()), build_output())
