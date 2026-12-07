import unittest
from pathlib import Path

from investment import portfolio as engine

DATA = Path(__file__).resolve().parents[1] / "data"


class Project2RegressionTests(unittest.TestCase):
    def check_window(self, window, weights, expected_return, volatility):
        sleeves, correlations = engine.estimate_from_csv(DATA / "prices.csv", last_36_months=window == 36)
        for sleeve in sleeves:
            sleeve["reserve_eligible"] = sleeve["name"] in {"LQD", "TLT"}
        details = engine.search_portfolio(sleeves, correlations, 0.08, 0.20, return_details=True)
        result = details["portfolio"]
        self.assertIsNotNone(result)
        actual = {sleeve["name"]: round(weight * 100, 8)
                  for sleeve, weight in zip(sleeves, result["weights"])}
        self.assertEqual(actual, weights)
        self.assertEqual(round(result["return"] * 100, 2), expected_return)
        self.assertEqual(round(result["volatility"] * 100, 2), volatility)
        self.assertEqual(details["mixes_tested"], 53130)

    def test_all_months(self):
        self.check_window("all", dict(QQQ=20, XLE=25, EWZ=0, LQD=55, TLT=0, FBMPX=0), 8.31, 11.43)

    def test_last_36_months(self):
        self.check_window(36, dict(QQQ=0, XLE=10, EWZ=0, LQD=80, TLT=0, FBMPX=10), 8.30, 7.40)
