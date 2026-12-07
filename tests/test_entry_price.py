import unittest
from dataclasses import replace

from corporate import COST_project1_revised as model
from corporate.edition_b import load_edition_b
from corporate.entry_price import build_entry_results, solve_boundary
from corporate.implied_return import implied_annual_return
from corporate.risk_free import load_risk_free_rate
from investment import portfolio as engine
from investment.satellite import CAP, OBJECTIVE, RESERVE_MIN, exposure, historical_inputs, load_holdings


class EntryPriceTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.results = build_entry_results()

    def test_hurdle_roots_match_eight_percent_and_next_cent_fails(self):
        cases = [entry["hurdle"] for case in self.results["scenarios"].values() for entry in case.values()]
        cases.extend(self.results["sensitivity"]["horizons"].values())
        cases.extend(row["hurdle"] for row in self.results["sensitivity"]["fixed_wacc"].values())
        for row in cases:
            with self.subTest(price=row["highest_cent"]):
                self.assertEqual(row["status"], "solved")
                self.assertTrue(row["monotonic"])
                self.assertAlmostEqual(row["at_root"], OBJECTIVE, delta=1e-6)
                self.assertGreaterEqual(row["at_cent"], OBJECTIVE)
                self.assertLess(row["above_cent"], OBJECTIVE)
                self.assertAlmostEqual(row["next_cent"] - row["highest_cent"], 0.01)

    def test_optimizer_switches_at_cent_boundary(self):
        for case, methods in self.results["scenarios"].items():
            for method, values in methods.items():
                with self.subTest(case=case, method=method):
                    boundary = values["optimizer"]
                    self.assertEqual(boundary["status"], "solved")
                    self.assertEqual(boundary["at_cent"], CAP)
                    self.assertEqual(boundary["above_cent"], 0)

    def test_full_optimizer_agrees_at_base_entry_boundary(self):
        decision, _, config = load_edition_b()
        rf = load_risk_free_rate(decision).decimal
        equity = model.calculate_cost_of_equity(rf, config=config)
        sleeves, correlations, *_ = historical_inputs("all")
        sigma = sleeves[-1]["volatility"]
        look_through = load_holdings()["percentage_of_net_assets"] / 100
        boundary = self.results["scenarios"]["base"]["full"]["optimizer"]
        for price, expected in ((boundary["highest_cent"], CAP), (boundary["next_cent"], 0)):
            with self.subTest(price=price):
                trial = replace(config, valuation={**config.valuation, "price": price})
                value = model.dcf(valuation_date=decision, config=trial, terminal_method="continuity",
                                  **model.SCENARIOS["base"])["per_share"]
                arithmetic = implied_annual_return(value, price, equity) + 0.5 * sigma ** 2
                candidates = [*sleeves[:-1], {**sleeves[-1], "return": arithmetic}]
                result = engine.search_portfolio(
                    candidates, correlations, OBJECTIVE, RESERVE_MIN, last_sleeve_max_units=1,
                    admissible=lambda weights: exposure(weights, look_through)[2] <= CAP + 1e-12,
                )
                self.assertEqual(result["weights"][-1], expected)
                self.assertLessEqual(exposure(result["weights"], look_through)[2], CAP + 1e-12)

    def test_results_are_deterministic(self):
        self.assertEqual(self.results, build_entry_results())

    def test_unbracketed_and_nonmonotonic_results_are_reported(self):
        unbracketed = solve_boundary(lambda price: 1.0, 0.08, 100, continuous=True)
        self.assertEqual(unbracketed.status, "unbracketed")
        self.assertIsNone(unbracketed.highest_cent)
        nonmonotonic = solve_boundary(lambda price: (price - 75) ** 2, 1, 100, continuous=True)
        self.assertEqual(nonmonotonic.status, "non-monotonic")
        self.assertIsNone(nonmonotonic.highest_cent)
