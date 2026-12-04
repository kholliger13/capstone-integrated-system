import hashlib
import json
import unittest
from datetime import date
from pathlib import Path
from tempfile import TemporaryDirectory

from corporate import COST_project1_revised as model
from corporate.risk_free import load_risk_free_rate


class EditionATests(unittest.TestCase):
    def assert_scenario_values(self, records, expected):
        for name, values in expected.items():
            for allocation, value in zip(("0", "63"), values):
                with self.subTest(scenario=name, allocation=allocation):
                    actual = records[name]["allocation_endpoints"][allocation]["valuation"]["per_share"]
                    self.assertEqual(round(actual, 2), value)

    def test_as_built(self):
        wacc = model.calculate_wacc(risk_free_override=0.0413)
        self.assertEqual(round(wacc * 100, 6), 7.963039)
        self.assert_scenario_values(model.run_scenarios(wacc=wacc), {
            "downside": (209.59, 211.84),
            "base": (267.53, 270.05),
            "upside": (308.16, 310.79),
        })

    def test_point_in_time(self):
        decision = date(2025, 10, 8)
        rate = load_risk_free_rate(decision)
        self.assertEqual(rate.series, "DGS10")
        self.assertEqual(rate.percent, 4.18)
        self.assertEqual(rate.decimal, 0.0418)
        self.assertEqual(rate.observation_date, date(2025, 10, 6))
        self.assertEqual(rate.vintage_date, date(2025, 10, 7))
        self.assertEqual(round(model.calculate_wacc(decision) * 100, 6), 8.012208)
        self.assert_scenario_values(model.run_scenarios(decision), {
            "downside": (207.60, 209.83),
            "base": (264.95, 267.45),
            "upside": (305.17, 307.78),
        })


class RiskFreeGateTests(unittest.TestCase):
    decision = date(2025, 10, 8)

    def setUp(self):
        directory = TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.snapshots = Path(directory.name)

    def write_snapshot(self, rows, *, vintage="2025-10-07"):
        path = self.snapshots / "DGS10_2024-08-01_2025-10-08_2025-10-07.csv"
        content = ("observation_date,DGS10_20251007\n" + rows).encode()
        path.write_bytes(content)
        path.with_suffix(".json").write_text(json.dumps({
            "series": "DGS10",
            "requested_vintage": vintage,
            "sha256": hashlib.sha256(content).hexdigest(),
        }))

    def test_same_day_observation_rejected(self):
        self.write_snapshot("2025-10-06,4.18\n2025-10-08,4.18\n")
        with self.assertRaisesRegex(ValueError, "same-day observation"):
            load_risk_free_rate(self.decision, snapshots=self.snapshots)

    def test_future_vintage_rejected(self):
        self.write_snapshot("2025-10-06,4.18\n", vintage="2025-10-09")
        with self.assertRaisesRegex(ValueError, "must precede decision date"):
            load_risk_free_rate(self.decision, snapshots=self.snapshots)

    def test_missing_observation_rejected(self):
        self.write_snapshot("2025-10-06,4.18\n2025-10-07,\n")
        with self.assertRaisesRegex(ValueError, "missing eligible rate"):
            load_risk_free_rate(self.decision, snapshots=self.snapshots)

    def test_uncaptured_decision_date_rejected(self):
        with self.assertRaisesRegex(ValueError, "captured prior-day vintage"):
            load_risk_free_rate(date(2025, 10, 9))
