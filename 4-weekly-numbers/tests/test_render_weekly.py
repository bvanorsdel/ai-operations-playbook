import contextlib
import copy
import io
import json
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
import render_weekly as weekly  # noqa: E402

SAMPLE = json.loads((ROOT / "sample" / "snapshot.json").read_text(encoding="utf-8"))
RULES = {"weeks_before_stop": 6}
PERSONAL = "looks like an email address or account id"


def channel(weeks=1, signups=0, complaints=0):
    return {"weeks_of_effort": weeks, "to_date": {"signups": signups, "complaints": complaints}}


class Verdicts(unittest.TestCase):
    def test_each_rule(self):
        cases = [
            (channel(weeks=9, signups=50, complaints=1), "PAUSE NOW"),
            (channel(weeks=6), "STOP"),
            (channel(weeks=5), "TOO EARLY"),
            (channel(weeks=9, signups=1), "KEEP"),
            (channel(weeks=0), "NOT STARTED"),
            (channel(weeks=9, signups=None), "NO VERDICT"),
        ]
        for case, expected in cases:
            self.assertTrue(weekly.verdict(case, RULES).startswith(expected), expected)

    def test_the_agreed_limit_is_used(self):
        self.assertTrue(weekly.verdict(channel(weeks=4), {"weeks_before_stop": 3}).startswith("STOP"))
        self.assertTrue(weekly.verdict(channel(weeks=4), {"weeks_before_stop": 10}).startswith("TOO EARLY"))

    def test_unread_complaints_are_mentioned(self):
        self.assertIn("complaints not read", weekly.verdict(channel(signups=3, complaints=None), RULES))


class Page(unittest.TestCase):
    def setUp(self):
        self.snapshot = copy.deepcopy(SAMPLE)

    def test_sample_page_is_current(self):
        self.assertEqual(weekly.render(SAMPLE), (ROOT / "sample" / "page.md").read_text(encoding="utf-8"))

    def test_an_unread_number_is_never_summed(self):
        self.assertIsNone(weekly.total(self.snapshot["channels"], "this_week", "replies"))
        self.assertIn("| Replies | not read |", weekly.render(self.snapshot))

    def test_change_with_an_unread_side_is_unknown(self):
        self.assertEqual(weekly.change(4, None), "?")
        self.assertEqual(weekly.change(4, 6), "-2")

    def test_personal_data_is_refused_without_repeating_it(self):
        address = "someone" + "@" + "example.com"
        accounts = ("0a1b2c3d-0000-4000-8000-0a1b2c3d4e5f", "ABC12345678901234567890", "480055501001")
        for private in (address, *accounts):
            for change in ({"gaps": [f"call {private}"]}, {private: 1}):
                with self.assertRaises(ValueError) as caught:
                    weekly.render({**self.snapshot, **change})
                self.assertIn(PERSONAL, str(caught.exception))
                self.assertNotIn(private, str(caught.exception))

    def test_ordinary_notes_are_not_mistaken_for_personal_data(self):
        self.snapshot["gaps"] = ["Read at 9:30 on 2027-03-08, 3 of 4 tools, 12 to 18 months, recommendations"]
        self.assertIn("recommendations", weekly.render(self.snapshot))

    def test_missing_and_invalid_counts_are_refused(self):
        for value in (-1, 1.5, "7", True):
            self.snapshot["channels"][0]["this_week"]["signups"] = value
            with self.assertRaises(ValueError):
                weekly.render(self.snapshot)
        del self.snapshot["channels"][0]["this_week"]["signups"]
        with self.assertRaises(ValueError):
            weekly.render(self.snapshot)

    def test_malformed_snapshots_are_refused_cleanly(self):
        for change in (
            {"rules": [6]}, {"rules": {"weeks_before_stop": 0}}, {"channels": ["email"]}, {"channels": {}},
            {"gaps": "abc"}, {"gaps": ["two\nlines"]}, {"week_start": "banana"}, {"week_start": "2027-04-01"},
        ):
            with self.assertRaises(ValueError, msg=change):
                weekly.render({**self.snapshot, **change})
        for change in ({"weeks_of_effort": -3}, {"name": ["Email"]}, {"name": "a\n## b"}, {"this_week": 42}, {"to_date": None}):
            first, *others = self.snapshot["channels"]
            with self.assertRaises(ValueError, msg=change):
                weekly.render({**self.snapshot, "channels": [{**first, **change}, *others]})

    def test_counts_that_cannot_all_be_true_are_refused(self):
        show = self.snapshot["channels"][1]
        show["this_week"]["signups"] = 1
        with self.assertRaisesRegex(ValueError, "lower than the last two weeks"):
            weekly.render(self.snapshot)
        show["to_date"]["signups"] = 1
        self.assertIn("KEEP: 1", weekly.render(self.snapshot))
        self.snapshot["channels"][5]["this_week"]["activity"] = 3
        with self.assertRaisesRegex(ValueError, "there was activity"):
            weekly.render(self.snapshot)

    def test_supplied_text_cannot_change_the_page(self):
        self.snapshot["channels"][0]["name"] = "Email | ![x](http://a.example)"
        page = weekly.render(self.snapshot)
        self.assertIn(r"| Email \| \!\[x\](http://a.example) | 180 |", page)

    def test_a_field_written_twice_is_refused(self):
        with self.assertRaises(ValueError):
            json.loads('{"gaps": ["first"], "gaps": []}', object_pairs_hook=weekly.no_repeats)

    def test_two_channels_with_one_name_are_refused(self):
        self.snapshot["channels"][1]["name"] = self.snapshot["channels"][0]["name"]
        with self.assertRaises(ValueError):
            weekly.render(self.snapshot)

    def test_broken_file_does_not_leak_its_contents(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "broken.json"
            path.write_text("{private words", encoding="utf-8")
            with contextlib.redirect_stderr(io.StringIO()) as err:
                self.assertEqual(weekly.main([str(path)]), 1)
        self.assertNotIn("private", err.getvalue())


if __name__ == "__main__":
    unittest.main()
