"""公开案例的关键数字。调整案例时一起复核。"""
import unittest
from math import ceil


class ExampleChecks(unittest.TestCase):
    def test_team_bonus(self):
        baseline = 960 * (85 - 45 - 10)
        added = 40 * (65 - 45 - 10)
        self.assertEqual(baseline, 28800)
        self.assertEqual(added - 3000, -2600)
        self.assertEqual(10 - 3000, -2990)
        self.assertEqual(added * 80 // 100, 320)
        self.assertEqual((65 - 85) * 40, -800)

    def test_output_and_labor(self):
        good_a, good_b = 10000 * 98 // 100, 10800 * 95 // 100
        fte_a, fte_b = 10 + 160 / 160, 9 + 480 / 160
        self.assertEqual(good_b - good_a, 460)
        self.assertAlmostEqual((10800 / 9) / (10000 / 10) - 1, 0.20)
        self.assertEqual(round((good_b / fte_b / (good_a / fte_a) - 1) * 100, 2), -4.03)
        self.assertEqual(round(88000 / good_a, 2), 8.98)
        self.assertEqual(round(96000 / good_b, 2), 9.36)
        self.assertEqual(good_b / (9 + 160 / 160), 1026)

    def test_pilot_threshold(self):
        orders = 30 * (50 - 30) / 100
        self.assertEqual(orders * 850 - 3600, 1500)
        self.assertEqual(ceil(3600 / 850), 5)
        self.assertEqual(orders * 500 - 3600, -600)
        self.assertEqual(ceil(3600 / 500), 8)

    def test_approval_total_time(self):
        self.assertEqual((6 + 8) - (9 + 4), 1)


if __name__ == "__main__":
    unittest.main()
