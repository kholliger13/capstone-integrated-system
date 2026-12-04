import unittest

from corporate import COST_project1_revised as model


class StatementReconciliationTests(unittest.TestCase):
    def test_forecast_net_income_matches_cash_flow_start(self):
        for name, config in model.SCENARIOS.items():
            for allocation in (0.0, 63.0):
                for row in model.project(lease_interest_in_costs=allocation, **config):
                    with self.subTest(scenario=name, allocation=allocation, year=row["year"]):
                        income_statement_net_income = row["pretax"] - row["tax"]
                        cash_flow_starting_net_income = row["cfo"] - row["da"] + row["delta_wc"]
                        self.assertAlmostEqual(income_statement_net_income, cash_flow_starting_net_income, places=8)
