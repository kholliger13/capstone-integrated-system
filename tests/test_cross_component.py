import json
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

from investment.satellite import run_comparison
from investment.valuation_handoff import ALLOCATIONS, HANDOFF, SCENARIOS


class CrossComponentTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.result = run_comparison("B", "base", "0", "5")

    def test_edition_b_base_components_disagree(self):
        historical = self.result["portfolios"]["Historical"]
        dcf = self.result["portfolios"]["DCF-implied"]
        self.assertEqual(historical["direct"], 0.05)
        self.assertEqual(dcf["direct"], 0.0)
        self.assertTrue(self.result["disagree"])
        self.assertEqual(self.result["mixes_tested"], {"Historical": 95634, "DCF-implied": 95634})
        self.assertTrue(historical["mandate_pass"] and dcf["mandate_pass"])
        self.assertAlmostEqual(historical["return"], 0.08117010226492918)
        self.assertAlmostEqual(dcf["return"], 0.08306309596108641)
        self.assertAlmostEqual(historical["volatility"], 0.1141968735729085)
        self.assertAlmostEqual(dcf["volatility"], 0.114256176994075)

    def test_both_editions_disagree_across_scenarios_and_allocations(self):
        for edition in ("A", "B"):
            for scenario in SCENARIOS:
                for allocation in ALLOCATIONS:
                    with self.subTest(edition=edition, scenario=scenario, allocation=allocation):
                        result = run_comparison(edition, scenario, allocation, "5")
                        self.assertEqual(result["portfolios"]["Historical"]["direct"], 0.05)
                        self.assertEqual(result["portfolios"]["DCF-implied"]["direct"], 0.0)
                        self.assertTrue(all(p["mandate_pass"] for p in result["portfolios"].values()))

    def test_return_conversion_and_issuer_exposure(self):
        historical = self.result["portfolios"]["Historical"]
        dcf = self.result["portfolios"]["DCF-implied"]
        self.assertAlmostEqual(self.result["arithmetic"], self.result["compound"] + 0.5 * self.result["volatility"] ** 2)
        self.assertAlmostEqual(dcf["indirect"], dcf["weights"]["QQQ"] * 1.797536029512 / 100)
        self.assertEqual(historical["total"], 0.05)
        self.assertEqual(historical["weights"]["QQQ"], 0.0)


class SharedInputFailureTests(unittest.TestCase):
    def setUp(self):
        directory = TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.path = Path(directory.name) / "handoff.json"
        self.payload = json.loads(HANDOFF.read_text())
        self.record = self.payload["editions"]["B"]

    def assert_rejected(self, message):
        self.path.write_text(json.dumps(self.payload))
        with self.assertRaisesRegex(ValueError, message):
            run_comparison("B", "base", "0", "5", handoff_path=self.path)

    def test_future_price_date_is_rejected(self):
        self.record["price_date"] = "2026-10-30"
        self.assert_rejected("price date is after the decision date")

    def test_model_hash_mismatch_is_rejected(self):
        self.record["model_file_sha256"] = "0" * 64
        self.assert_rejected("model SHA256 does not match")

    def test_missing_required_field_is_rejected(self):
        del self.record["scenarios"]["base"]["0"]["implied_annual_returns"]["5"]
        self.assert_rejected("missing required field '5'")

    def test_nonfinite_implied_return_is_rejected(self):
        self.record["scenarios"]["base"]["0"]["implied_annual_returns"]["5"] = float("nan")
        self.assert_rejected("5-year implied return must be a finite number")
