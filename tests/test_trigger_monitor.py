import math
import unittest

from corporate.entry_price import build_entry_results
from corporate.trigger_monitor import evaluate_triggers, monitor_defaults, validate_inputs


class TriggerMonitorTests(unittest.TestCase):
    def test_frozen_defaults_fire_no_triggers_and_retain_direct_weight(self):
        result = evaluate_triggers(*monitor_defaults())
        self.assertFalse(any(row["fired"] for row in result["signals"]))
        self.assertEqual(result["cost_weight"], 0)
        self.assertFalse(result["decision_changes"])

    def test_defaults_match_frozen_hurdle_and_optimizer_entry_to_the_cent(self):
        result = evaluate_triggers(*monitor_defaults())
        self.assertEqual(result["entry_price"], 251.44)
        self.assertEqual(result["frozen_hurdle_price"], 290.08)
        self.assertEqual(round(result["value_per_share"], 2), 269.25)

    def test_price_below_base_optimizer_entry_fires_and_picks_five_percent(self):
        _, rate, margin, qqq = monitor_defaults()
        base_entry = build_entry_results()["scenarios"]["base"]["full"]["optimizer"]["highest_cent"]
        result = evaluate_triggers(base_entry * 0.95, rate, margin, qqq)
        self.assertTrue(result["signals"][0]["fired"])
        self.assertEqual(result["cost_weight"], 0.05)
        self.assertLessEqual(result["scenario_exposure"], 0.05)
        self.assertTrue(result["decision_changes"])

    def test_invalid_inputs_raise_instead_of_clamping(self):
        for inputs in ((0, .05, .11, .02), (100, -.01, .11, .02), (100, .16, .11, .02),
                       (100, .05, .049, .02), (100, .05, .251, .02), (100, .05, .11, .16),
                       (100, .05, .11, -.01), (math.nan, .05, .11, .02)):
            with self.subTest(inputs=inputs), self.assertRaises(ValueError):
                validate_inputs(*inputs)
