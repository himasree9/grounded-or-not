import json
import subprocess
import sys
import unittest
from pathlib import Path

from checker import EXAMPLES, check


class CheckerTests(unittest.TestCase):
    def test_examples(self):
        expected = [
            ["supported"],
            ["unsupported"],
            ["supported", "contradicted", "unsupported"],
        ]
        for (name, reference, answer), verdicts in zip(EXAMPLES, expected):
            with self.subTest(name=name):
                self.assertEqual([v.verdict for v in check(reference, answer)], verdicts)

    def test_evidence_and_normalization(self):
        result = check("Shipping fees are non-refundable.", "Shipping fees are not refundable.")[0]
        self.assertEqual(result.verdict, "supported")
        self.assertEqual(result.evidence, "Shipping fees are non-refundable.")

    def test_changed_details_are_not_supported(self):
        reference = "Products can be returned within 30 days."
        for answer in [
            "Products can be returned within 60 days.",
            "Products can be returned.",
            "Products must be returned within 30 days.",
        ]:
            with self.subTest(answer=answer):
                self.assertEqual(check(reference, answer)[0].verdict, "unsupported")

    def test_conflicting_reference(self):
        result = check("Shipping fees are refundable. Shipping fees are not refundable.",
                       "Shipping fees are refundable.")[0]
        self.assertEqual(result.verdict, "unsupported")
        self.assertIsNone(result.evidence)

    def test_word_order_matters(self):
        self.assertEqual(check("Customers pay shipping.", "Shipping pays customers.")[0].verdict,
                         "unsupported")

    def test_empty_answer(self):
        self.assertEqual(check("A policy.", ""), [])

    def test_cli_demo(self):
        output = subprocess.check_output(
            [sys.executable, str(Path(__file__).with_name("checker.py")), "--demo"], text=True)
        decoder = json.JSONDecoder()
        objects = []
        while output.strip():
            value, end = decoder.raw_decode(output.lstrip())
            objects.append(value)
            output = output.lstrip()[end:]
        self.assertEqual([obj["example"] for obj in objects], ["supported", "unsupported", "mixed"])


if __name__ == "__main__":
    unittest.main()
