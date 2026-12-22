"""Exercise the calculator without installing any packages."""

import json
import subprocess
import sys
import unittest
from pathlib import Path

import saunacost


class CostTests(unittest.TestCase):
    def cli(self, *args, expected=0):
        result = subprocess.run(
            [sys.executable, str(Path(saunacost.__file__)), *args],
            capture_output=True, text=True,
        )
        self.assertEqual(result.returncode, expected, result.stderr)
        return result

    def test_no_break_even_at_or_below_utility(self):
        for alt in (1, 2):
            with self.subTest(alt=alt):
                self.assertEqual(saunacost.break_even_sessions(120, alt, 2), float("inf"))
                args = ("--gear", "120", "--week", "3", "--alt", str(alt),
                        "--kwh", "2", "--rate", "1")
                self.assertRegex(self.cli(*args).stdout, r"Break-even\s+never")
                data = json.loads(self.cli(*args, "--json").stdout)
                self.assertIsNone(data["break_even_visits"])

    def test_positive_savings_and_amortization(self):
        costs = [saunacost.session_cost(120, n, 2) for n in (1, 10, 20)]
        self.assertEqual(costs, [122, 14, 8])
        result = self.cli("--gear", "120", "--week", "3", "--alt", "8",
                          "--kwh", "2", "--rate", "1", "--json")
        data = json.loads(result.stdout)
        self.assertEqual(data["break_even_visits"], 20)
        self.assertEqual(data["annual_sessions"], 156)

    def test_missing_inputs_outside_compare_mode(self):
        for missing in ("--gear", "--week", "--alt"):
            with self.subTest(missing=missing):
                args = [arg for key in ("--gear", "--week", "--alt")
                        if key != missing for arg in (key, "3")]
                result = self.cli(*args, expected=2)
                self.assertIn(missing, result.stderr.splitlines()[-1])

    def test_compare_defaults(self):
        args = ("--compare", "2", "4", "--json")
        defaults = json.loads(self.cli(*args).stdout)
        explicit = self.cli(*args, "--gear", "2500", "--alt", "22", "--months", "36")
        self.assertEqual(defaults, json.loads(explicit.stdout))
        self.assertEqual([row["week"] for row in defaults["compare"]], [2, 4])
