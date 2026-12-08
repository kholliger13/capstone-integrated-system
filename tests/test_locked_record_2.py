import unittest

from tools.run_locked_record_2 import run_locked_record_2


class LockedRecord2Tests(unittest.TestCase):
    def test_terminal_growth_stress_reproduces_locked_outputs(self):
        before, stress = run_locked_record_2().values()
        expected = {
            "risk_free": 0.0499, "growth": 0.025, "cost_of_equity": 0.089010332,
            "wacc": 0.08812082400178495, "value": 253.07074436551622,
            "compound": -0.16977931898960252, "cost_weight": 0,
            "portfolio_return": 0.08306309596108641, "portfolio_volatility": 0.114256176994075,
            "hurdle": 272.64, "optimizer_entry": 236.28, "terminal_roic": 0.06640303708036824,
        }
        for key, value in expected.items():
            self.assertAlmostEqual(stress[key], value, places=8, msg=key)
        self.assertEqual(before["growth"], 0.03)
        for key in ("risk_free", "cost_of_equity", "wacc", "pv_explicit", "mandates"):
            self.assertEqual(before[key], stress[key])
        self.assertTrue(stress["mandates"]["DCF-implied"])
        for row in (before, stress):
            self.assertGreater(row["wacc"], row["growth"])
            self.assertGreater(row["terminal_roic"], row["growth"])
