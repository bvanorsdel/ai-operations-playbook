import contextlib
import datetime
import io
import sys
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(HERE))
import check_watches  # noqa: E402

GOOD = """# List
## Open
### One
- watching: a thing: with a colon
- check: look
- closes: fine
- becomes work: broken
- next: 2027-01-10
- owner: Dana
- added: 2027-01-01

## Closed
- 2027-01-04: anything at all
"""


class Watches(unittest.TestCase):
    def problems(self, *change):
        return check_watches.read(GOOD.replace(*change) if change else GOOD)[1]

    def test_a_complete_watch_passes(self):
        watches, problems = check_watches.read(GOOD)
        self.assertEqual(problems, [])
        self.assertEqual((watches[0]["watching"], watches[0]["next"]), ("a thing: with a colon", datetime.date(2027, 1, 10)))

    def test_what_is_wrong_is_named(self):
        for change, expected in (
            (("- check: look\n", ""), "missing 'check'"), (("- closes: fine", "- closes:"), "missing 'closes'"),
            (("2027-01-10", "next week"), "must be a date"), (("2027-01-10", "20270110"), "must be a date"), (("2027-01-10", "2027-02-30"), "must be a date"),
            (("- owner: Dana", "- owner: Dana\n- owner: Sam"), "there twice"), (("- check: look", "- check: look\nand also this"), "can't read"),
            (("### One\n", "One\n"), "belongs to no watch"), (("## Open", "## Later"), "exactly one"),
        ):
            self.assertIn(expected, " ".join(self.problems(*change)), change)

    def run_main(self, *arguments):
        with contextlib.redirect_stdout(io.StringIO()) as out:
            code = check_watches.main(list(arguments))
        return code, out.getvalue()

    def test_the_example_list_is_complete_and_due_is_not_a_failure(self):
        code, out = self.run_main("--due", "--today", "2027-01-15")
        self.assertEqual(code, 0)
        self.assertIn("DUE   2027-01-11  AI: Refund emails", out)
        self.assertNotIn("courier", out)


if __name__ == "__main__":
    unittest.main()
