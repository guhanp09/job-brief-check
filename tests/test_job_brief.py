import json
from pathlib import Path
import unittest

from evaluate import score
from job_brief import FIELDS, Field, MISSING, parse_field, reconcile, render, rules, split_listing


class JobBriefTests(unittest.TestCase):
    def test_rules_keep_explicit_contradiction(self):
        lines = ["Pay: ₹18,000 monthly", "Pay: ₹20,000 monthly", "Shift: 9 am to 6 pm"]
        self.assertEqual(rules(lines)["pay"], Field("conflict", (1, 2)))
        self.assertEqual(reconcile(lines, {"pay": {"status": "stated", "lines": [1]}})["pay"],
                         Field("conflict", (1, 2)))

    def test_invalid_and_duplicate_source_ids_cannot_be_displayed(self):
        self.assertIsNone(parse_field({"status": "stated", "lines": [4]}, 3))
        self.assertIsNone(parse_field({"status": "stated", "lines": [True]}, 3))
        self.assertIsNone(parse_field({"status": "conflict", "lines": [1, 1]}, 3))
        self.assertEqual(reconcile(["Hiring urgently."], {"pay": {"status": "stated", "lines": [4]}})["pay"],
                         MISSING)

    def test_interview_timing_cannot_be_stated_as_work_shift(self):
        lines = ["Interview from 9 am to 6 pm.", "Hiring night staff."]
        decision = reconcile(lines, {"shift": {"status": "stated", "lines": [1]}})["shift"]
        self.assertEqual(decision.status, "unclear")

    def test_up_to_is_not_a_fixed_monthly_amount(self):
        lines = ["Pay: Up to ₹25k monthly with incentives."]
        proposed = {"pay": {"status": "stated", "lines": [1]}}
        self.assertEqual(reconcile(lines, proposed)["pay"], Field("unclear", (1,)))

    def test_review_uses_listing_text_and_fixed_question(self):
        lines = ["Role at Kilpauk, Chennai."]
        result = reconcile(lines, {"workplace": {"status": "stated", "lines": [1]}})
        brief = render(lines, result)
        self.assertEqual(brief["workplace"]["evidence"], [{"line": 1, "text": lines[0]}])
        self.assertIn("monthly pay", brief["pay"]["ask"])
        self.assertIsNone(brief["workplace"]["ask"])

    def test_documented_default_example_shows_source_quotes(self):
        example = Path(__file__).parents[1] / "fixtures/quick-example.txt"
        lines = split_listing(example.read_text(encoding="utf-8"))
        brief = render(lines, rules(lines))
        self.assertEqual(brief["pay"]["status"], "stated")
        self.assertEqual(brief["pay"]["evidence"][0]["line"], 2)
        self.assertEqual(brief["workplace"]["status"], "stated")
        self.assertEqual(brief["shift"]["status"], "unclear")
        self.assertIn("rotate", brief["shift"]["ask"])

    def test_input_bounds_and_numbering(self):
        self.assertEqual(split_listing("A\n\n B \n"), ["A", "B"])
        for text in (" ", "line\n" * 33, "x" * 6001):
            with self.assertRaises(ValueError):
                split_listing(text)

    def test_corpus_labels_and_summary_reconcile(self):
        cases = json.loads((Path(__file__).parents[1] / "fixtures/listings.json").read_text(encoding="utf-8"))
        self.assertEqual(len(cases), 16)
        observations = {}
        for case in cases:
            self.assertEqual(set(case["gold"]), set(FIELDS))
            response = {key: {"status": status, "lines": refs} for key, (status, refs) in case["gold"].items()}
            for label in response.values():
                self.assertIsNotNone(parse_field(label, len(case["listing"])))
            observations[case["id"]] = {"response": response}
        report = score(cases, {"model": "oracle-test", "observations": observations})
        self.assertEqual(report["metrics"]["model"]["field_exact"], 48)
        self.assertEqual(report["metrics"]["model"]["incorrect_stated"], 0)


if __name__ == "__main__":
    unittest.main()
