"""在仓库根目录运行 python3 -B -m unittest discover -s tests。"""

import subprocess
import sys
import unittest
from decimal import Decimal as D
from pathlib import Path

SCRIPTS = Path(__file__).resolve().parents[1] / "skills" / "hr-headcount" / "scripts"
sys.path.insert(0, str(SCRIPTS))
import headcount as hc


class HeadcountTests(unittest.TestCase):
    def cli(self, *args):
        return subprocess.run([sys.executable, "-B", str(SCRIPTS / "headcount.py"), *args],
                              capture_output=True, encoding="utf-8")

    def test_total_and_marginal(self):
        rows = hc.calculate(D(12), [D(9000), D(9000)], [1200, 1700])
        self.assertEqual([r.net for r in rows], [0, 5400, 2400])
        self.assertEqual(rows[2].delta_volume, 500)
        self.assertEqual(rows[2].delta_net, -3000)
        self.assertEqual(rows[2].break_even, 750)
        self.assertEqual(rows[2].total_break_even, 1500)
        self.assertEqual(hc.best(rows).people, 1)

    def test_irregular_costs_and_fractional_amounts(self):
        rows = hc.calculate(D("0.1"), [D("0.3"), D("0.41")], [3, 9])
        self.assertEqual([r.break_even for r in rows], [0, 3, 5])
        self.assertEqual(rows[-1].total_break_even, 8)
        self.assertEqual(rows[-1].net, D("0.19"))
        self.assertEqual(hc.best(rows).people, 2)

    def test_nonmonotonic(self):
        rows = hc.calculate(D(10), [D(20)] * 3, [4, 3, 12])
        self.assertEqual(rows[2].delta_volume, -1)
        self.assertEqual(hc.best(rows).people, 3)

    def test_ties_use_smallest_headcount(self):
        self.assertEqual(hc.best(hc.calculate(D(10), [D(10)] * 2, [1, 2])).people, 0)
        self.assertEqual(hc.best(hc.calculate(D(10), [D(10)] * 2, [2, 3])).people, 1)

    def test_nonpositive_margin(self):
        for margin in (D(0), D(-1)):
            rows = hc.calculate(margin, [D(1)], [10])
            self.assertEqual(hc.best(rows).people, 0)
            self.assertIsNone(rows[1].break_even)
            self.assertIn("不可达", hc.report(margin, rows))
        self.assertEqual(hc.boxes(D(0), D(0)), 0)

    def test_example_and_custom(self):
        default = self.cli()
        self.assertEqual(default.returncode, 0)
        self.assertIn("虚构示例", default.stdout)
        self.assertIn("-3,000.00", default.stdout)
        custom = self.cli("--margin", "12", "--costs", "9000", "9000", "--volumes", "1200", "2100")
        self.assertEqual(custom.returncode, 0)
        self.assertIn("建议增员 2 人", custom.stdout)
        self.assertIn("7,200.00", custom.stdout)
        self.assertNotIn("虚构示例", custom.stdout)

    def test_negative_quantity(self):
        result = self.cli("--margin", "1.25", "--costs", "0.15", "--volumes", "-1")
        self.assertEqual(result.returncode, 0)
        self.assertIn("-1.40", result.stdout)
        self.assertIn("销量下降", result.stdout)

    def test_bad_arguments(self):
        for args in [
            "--margin 12", "--margin 12 --costs 10 12 --volumes 20",
            "--margin 12 --costs -10 --volumes 3", "--margin NaN --costs 1 --volumes 1",
            "--margin 12 --costs inf --volumes 3", "--margin 12 --costs 10 --volumes 2.5",
        ]:
            with self.subTest(args=args):
                result = self.cli(*args.split())
                self.assertEqual(result.returncode, 2)
                self.assertNotIn("Traceback", result.stderr)


if __name__ == "__main__":
    unittest.main()
