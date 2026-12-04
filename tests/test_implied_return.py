import unittest

from corporate.implied_return import implied_annual_return


class ImpliedReturnTests(unittest.TestCase):
    def test_value_equal_to_price_returns_cost_of_equity_exactly(self):
        self.assertEqual(implied_annual_return(100, 100, 0.08), 0.08)

    def test_higher_value_increases_return(self):
        self.assertLess(
            implied_annual_return(75, 100, 0.08),
            implied_annual_return(125, 100, 0.08),
        )

    def test_bad_inputs_raise(self):
        for args in ((0, 100, 0.08, 5), (100, -1, 0.08, 5), (100, 100, 0.08, 0),
                     (100, 100, -1, 5), (100, 100, 0.08, float("inf"))):
            with self.subTest(args=args), self.assertRaises(ValueError):
                implied_annual_return(*args)
