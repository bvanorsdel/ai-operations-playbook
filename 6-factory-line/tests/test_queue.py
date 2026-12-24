import json
import sys
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(HERE))
import change_risk  # noqa: E402
import check_description  # noqa: E402
import queue_plan  # noqa: E402

RULES = change_risk.load()


def change(number, *files, **extra):
    return {"number": number, "title": f"Change {number}", "body": "", "isDraft": False, "mergeable": "MERGEABLE",
            "files": [{"path": f, "changeType": "MODIFIED"} for f in files], "changedFiles": len(files), "additions": 1, "deletions": 0,
            "statusCheckRollup": [{"conclusion": "SUCCESS"}], **extra}


def numbers(changes):
    return [r["number"] for r in queue_plan.plan(changes, RULES) if "order" in r]


class Risk(unittest.TestCase):
    def test_the_riskiest_file_decides(self):
        self.assertEqual(change_risk.rate(["help/a.md", "billing/tax.py"], RULES), ("high", ["Money"]))
        self.assertEqual(change_risk.rate(["help/a.md"], RULES)[0], "medium")
        self.assertEqual(change_risk.rate(["search/a.py"], RULES), ("low", []))

    def test_letter_case_and_slashes_do_not_hide_a_file(self):
        self.assertEqual(change_risk.rate(["Billing\\Tax.py"], RULES)[0], "high")

    def test_the_risk_list_protects_itself(self):
        self.assertEqual(change_risk.rate(["6-factory-line/change-risk.toml"], RULES)[0], "high")

    def test_an_unknown_file_list_is_high_risk(self):
        self.assertEqual(change_risk.rate([], RULES)[0], "high")


class Queue(unittest.TestCase):
    def state(self, **extra):
        return queue_plan.state_of(change(1, "a", **extra))

    def test_silence_is_never_a_pass(self):
        self.assertEqual(self.state(statusCheckRollup=[]), "no checks ran")
        self.assertEqual(self.state(statusCheckRollup=None), "no checks ran")
        self.assertEqual(self.state(statusCheckRollup=[{"conclusion": "SUCCESS"}, {"status": "QUEUED"}]), "checks running")
        self.assertEqual(self.state(statusCheckRollup=[{"conclusion": "TIMED_OUT"}]), "checks failing")
        self.assertEqual(self.state(mergeable="UNKNOWN"), "not known yet")

    def test_other_reasons_to_wait(self):
        self.assertEqual(self.state(isDraft=True), "draft")
        self.assertEqual(self.state(mergeable="CONFLICTING"), "conflict")
        self.assertEqual(self.state(reviewDecision="CHANGES_REQUESTED"), "changes asked for")

    def test_needed_changes_go_first(self):
        self.assertEqual(numbers([change(1, "a", body="Depends on #2 and #3"), change(2, "b", additions=99), change(3, "c")]), [3, 2, 1])

    def test_a_change_waits_when_what_it_needs_is_not_ready(self):
        rows = queue_plan.plan([change(1, "a", body="Depends on #2"), change(2, "b", isDraft=True)], RULES)
        self.assertNotIn("order", rows[0])
        self.assertIn("waits for #2", queue_plan.table(rows))

    def test_a_circle_does_not_hang(self):
        self.assertEqual(numbers([change(1, "a", body="After #2"), change(2, "b", body="After #1")]), [])

    def test_overlap_then_size(self):
        self.assertEqual(numbers([change(1, "x"), change(2, "x", "y"), change(3, "z", additions=500)]), [3, 1, 2])

    def test_a_cut_off_file_list_needs_a_person(self):
        row = queue_plan.plan([change(1, "a", changedFiles=300)], RULES)[0]
        self.assertEqual(row["risk"], "high")

    def test_a_rename_cannot_hide_where_a_file_came_from(self):
        for kind in ("RENAMED", "COPIED", None):
            row = queue_plan.plan([change(1, files=[{"path": "help/a.md", "changeType": kind}], changedFiles=1)], RULES)[0]
            self.assertEqual(row["risk"], "high", kind)

    def test_the_sample(self):
        rows = queue_plan.plan(json.loads((HERE / "sample" / "queue.json").read_text(encoding="utf-8")), RULES)
        self.assertEqual([(r["number"], r.get("order")) for r in rows], [(43, 1), (41, 2), (42, 3), (44, None)])


class Description(unittest.TestCase):
    GOOD = "## What changed\nA\n## Why\nB\n## How to test\nC\n## Risks\nNone\n\nReview: ran, 2 findings, 2 fixed\nRisk: low\n"

    def test_a_full_description_passes(self):
        self.assertEqual(check_description.problems(self.GOOD), [])
        self.assertEqual(check_description.problems(self.GOOD.replace("\n", "\r\n")), [])
        self.assertEqual(check_description.problems(self.GOOD.replace("ran, 2 findings, 2 fixed", "skipped: spelling only")), [])

    def test_what_is_missing_is_named(self):
        self.assertIn("no '## Why' section", check_description.problems(self.GOOD.replace("## Why\nB\n", "")))
        self.assertIn("'## Why' is empty", check_description.problems(self.GOOD.replace("Why\nB", "Why\n<!-- fill in -->")))
        self.assertIn("'## Risks' is empty", check_description.problems(self.GOOD.replace("None\n", "")))

    def test_a_bare_review_line_is_not_enough(self):
        for line in ("Review: skipped", "Review: ran", "Review: ran, <how many>", ""):
            text = self.GOOD.replace("Review: ran, 2 findings, 2 fixed", line)
            self.assertTrue(any("Review" in p for p in check_description.problems(text)), line)

    def test_the_blank_template_does_not_pass(self):
        self.assertTrue(check_description.problems((HERE / "description-template.md").read_text(encoding="utf-8")))


if __name__ == "__main__":
    unittest.main()
