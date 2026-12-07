import unittest

from tools.run_locked_record import run_locked_record


class LockedRecordTests(unittest.TestCase):
    def test_only_risk_free_stress_reproduces_locked_outputs(self):
        rows = run_locked_record()
        expected = {
            "cost_of_equity": 0.079010332, "wacc": 0.07828129271086949,
            "value": 320.5802238146188, "compound": -0.1375655269165732,
            "cost_weight": 0, "portfolio_return": 0.08306309596108641,
            "portfolio_volatility": 0.114256176994075, "hurdle": 328.04,
            "optimizer_entry": 284.13,
        }
        for key, value in expected.items():
            self.assertAlmostEqual(rows["stress"][key], value, places=8, msg=key)
        self.assertEqual(rows["before"]["mandates"], rows["stress"]["mandates"])
