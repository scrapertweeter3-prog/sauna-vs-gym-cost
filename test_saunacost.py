import json
import subprocess
import sys
import unittest
from pathlib import Path


CLI = Path(__file__).with_name("saunacost.py")


def run_cli(*args):
    return subprocess.run(
        [sys.executable, str(CLI), "--gear", "2500", "--alt", "22", *args],
        capture_output=True,
        text=True,
        check=True,
    ).stdout


def reject_non_json_constant(token):
    raise ValueError(f"Invalid JSON constant: {token}")


class EmptySessionWindowTests(unittest.TestCase):
    def test_json_uses_null_when_the_window_has_no_sessions(self):
        for week, months in (("0", "12"), ("4", "0")):
            with self.subTest(week=week, months=months):
                output = run_cli("--week", week, "--months", months, "--json")
                result = json.loads(output, parse_constant=reject_non_json_constant)
                self.assertEqual(result["sessions_in_window"], 0)
                self.assertIsNone(result["amortized_cost_per_session"])
                self.assertEqual(result["break_even_visits"], 115.4)

    def test_text_explains_why_amortized_cost_is_unavailable(self):
        output = run_cli("--week", "0", "--months", "12")
        self.assertIn("n/a (no sessions in window)", output)
        self.assertNotRegex(output, r"\$\s*inf")
        self.assertRegex(output, r"Break-even vs \$22/visit\s+115 visits")

    def test_positive_sessions_still_have_a_numeric_amortized_cost(self):
        output = run_cli("--week", "4", "--months", "36", "--json")
        result = json.loads(output, parse_constant=reject_non_json_constant)
        self.assertEqual(result["amortized_cost_per_session"], 4.3357)
