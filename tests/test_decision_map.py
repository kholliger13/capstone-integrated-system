import json
import unittest

from corporate import COST_project1_revised as model
from corporate.decision_map import CACHE, build_map, evaluate_cell, frozen_inputs, input_hashes, optimizer_grid


class DecisionMapTests(unittest.TestCase):
    def test_model_base_cell_reproduces_frozen_value_and_optimizer_entry(self):
        decision, _, config, rate, _, _ = frozen_inputs()
        price = config.valuation["price"]
        margin = model.MODEL_ASSUMPTIONS["gross_margin"]
        cell = evaluate_cell(config, decision, rate, margin, 0.03, price, optimizer_grid(), price)
        self.assertEqual(cell["status"], "valid")
        self.assertEqual(round(cell["value_per_share"], 2), 269.25)
        self.assertEqual(cell["entry_price"], 251.44)

    def test_entry_boundary_is_nondecreasing_by_margin_and_cache_is_current(self):
        cache = json.loads(CACHE.read_text())
        fresh = build_map()
        self.assertEqual(cache["input_hashes"], input_hashes())
        self.assertEqual(cache["rows"], fresh["rows"])
        for column in zip(*(row["cells"] for row in cache["rows"]), strict=True):
            prices = [cell["entry_price"] for cell in column if cell.get("entry_price") is not None]
            self.assertEqual(prices, sorted(prices))

    def test_invalid_cells_are_flagged_without_valuation_or_entry_price(self):
        decision, _, config, rate, _, _ = frozen_inputs()
        price = config.valuation["price"]
        for margin, growth in ((0.11, 0.20), (0.05, 0.03)):
            cell = evaluate_cell(config, decision, rate, margin, growth, price, optimizer_grid(), price)
            self.assertEqual(cell["status"], "invalid")
            self.assertTrue(cell["reason"])
            self.assertNotIn("value_per_share", cell)
            self.assertNotIn("entry_price", cell)
