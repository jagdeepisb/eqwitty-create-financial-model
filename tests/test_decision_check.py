import unittest
from tools.decision_check import monthly


class MonthlyCash(unittest.TestCase):
    def test_threshold(self):
        rows = [(0, 28, 0, 76), (0, 28, 0, 48), (0, 29, 0, 19)]
        self.assertEqual(monthly(104, 20, rows, 3), (-85, 19, -1, 3))
        rows[-1] = (0, 28, 0, 20)
        self.assertEqual(monthly(104, 20, rows, 3), (-84, 20, 0, None))
        for invalid in [rows[:2], rows + rows, rows[:2] + [(0, 29, 0, 20)]]:
            with self.assertRaises(ValueError):
                monthly(104, 20, invalid, 3)
        for value in ["", None, False, 1.1, -1]:
            with self.assertRaises(ValueError):
                monthly(104, 20, [(value, 0, 0, 104)], 1)

    def test_annual_flow_and_closing_stock(self):
        rows = [(10, 8, -1, n) for n in range(51, 63)]
        self.assertEqual(monthly(50, 20, rows, 12), (12, 62, 30, None))
