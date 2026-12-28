import contextlib
import io
import json
import re
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
import review_report  # noqa: E402


def finding(result, change=1, round=1, reviewer="a"):
    return {"id": "x", "change": change, "round": round, "reviewer": reviewer, "severity": "low", "result": result, "summary": f"problem {change}",
            "link": "task 1", "approved_by": "Dana"}


class ReviewReport(unittest.TestCase):
    def test_unjudged_findings_do_not_count_either_way(self):
        rows = [finding("fixed"), finding("false_positive"), finding("already_fixed"), finding("needs_person")]
        text = review_report.report(rows)
        self.assertIn("1 / 2", text)
        self.assertIn("50%", text)
        self.assertEqual(review_report.by_reviewer(rows)["a"]["not_judged"], 2)
        self.assertRegex(text, r"50%\s+2")

    def test_accepted_risk_counts_as_a_real_finding(self):
        self.assertEqual(review_report.by_reviewer([finding("risk_accepted")])["a"]["real"], 1)

    def test_small_samples_are_labelled(self):
        self.assertIn("small sample", review_report.report([finding("fixed")] * 19))
        self.assertNotIn("small sample", review_report.report([finding("fixed")] * 20))

    def test_nothing_judged_is_not_zero_percent(self):
        self.assertIn("n/a", review_report.report([finding("needs_person")]))

    def test_a_miss_never_rounds_up_to_a_perfect_score(self):
        self.assertIn("99%", review_report.report([finding("fixed")] * 399 + [finding("false_positive")]))
        self.assertIn("100%", review_report.report([finding("fixed")] * 20))

    def test_the_rounds_line(self):
        rows = [finding("fixed", change=c, round=r) for c, r in ((1, 1), (2, 1), (3, 1), (4, 9), (4, 2))]
        self.assertIn("5 findings on 4 changes.\nLast round with a finding: median 1, most 9.", review_report.report(rows))

    def test_a_field_written_twice_is_refused(self):
        with self.assertRaises(ValueError):
            json.loads('{"result": "false_positive", "result": "fixed"}', object_pairs_hook=review_report.no_repeats)

    def test_no_findings(self):
        self.assertEqual(review_report.report([]), "No findings recorded.")

    def test_audit_repeats_with_the_same_seed_and_hides_the_result(self):
        rows = [{**finding("false_positive", change=n, reviewer="vendor-z"), "id": f"f{n}"} for n in range(1, 31)]
        first = review_report.audit(rows, 5, "x")
        self.assertEqual(first, review_report.audit(rows, 5, "x"))
        self.assertNotEqual(first, review_report.audit(rows, 5, "y"))
        ids = re.findall(r"\[ \] (f\d+)  change (\d+), low: problem (\d+)", first)
        self.assertEqual(len({i for i, _, _ in ids}), 5)
        self.assertTrue(all(i == f"f{change}" and change == problem for i, change, problem in ids))
        self.assertNotIn("false_positive", first)
        self.assertNotIn("vendor-z", first)

    def test_audit_skips_findings_nobody_judged(self):
        rows = [finding("needs_person"), finding("already_fixed"), {**finding("fixed"), "id": "judged"}]
        text = review_report.audit(rows, 3, "x")
        self.assertEqual(text.count("[ ]"), 1)
        self.assertIn("[ ] judged", text)

    def test_bad_rows_are_refused(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "bad.jsonl"
            good = finding("fixed")
            for rows, message in (
                ([finding("looks fine")], "unknown result"),
                ([{**good, "round": "2"}], "'round'"),
                ([{**good, "round": -1}], "'round'"),
                ([{**good, "reviewer": None}], "'reviewer'"),
                ([["fixed"]], "not an object"),
                ([good, good], "used twice"),
                ([{**good, "reviewer": "a "}], "extra spaces"),
                ([{**good, "summary": "two\nlines"}], "more than one line"),
                ([good, {**good, "id": "y", "reviewer": "A"}], "written two ways"),
                ([{**finding("deferred"), "link": ""}], "needs a 'link'"),
                ([{**finding("deferred"), "severity": "high", "approved_by": ""}], "a person has to agree"),
                ([{**finding("risk_accepted"), "approved_by": None}], "a person has to agree"),
            ):
                path.write_text("\n".join(map(json.dumps, rows)), encoding="utf-8")
                with contextlib.redirect_stderr(io.StringIO()) as err:
                    self.assertEqual(review_report.main([str(path)]), 1)
                self.assertIn(message, err.getvalue())

    def test_sample_file_loads(self):
        self.assertGreater(len(review_report.load(ROOT / "sample" / "outcomes.jsonl")), 50)


if __name__ == "__main__":
    unittest.main()
