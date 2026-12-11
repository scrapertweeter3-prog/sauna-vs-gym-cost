import subprocess
import sys
import unittest
from pathlib import Path


class CompareSummaryTests(unittest.TestCase):
    def summary(self, *habits):
        result = subprocess.run(
            [sys.executable, str(Path(__file__).with_name("saunacost.py")),
             "--gear", "2500", "--months", "36", "--compare", *habits],
            check=True, capture_output=True, text=True,
        )
        return result.stdout.splitlines()[-1]

    def test_equal_or_indistinguishable_costs_tie(self):
        for habits in [("4", "4"), ("4", "4.0001")]:
            with self.subTest(habits=habits):
                self.assertEqual(self.summary(*habits), "tie at $4.34/session")

    def test_distinct_costs_report_the_savings(self):
        self.assertEqual(self.summary("4", "4.001"), "4.001 sessions/week wins, saves $0.01/session")
        self.assertEqual(self.summary("2", "5"), "5 sessions/week wins, saves $4.79/session")
