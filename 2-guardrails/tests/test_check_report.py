import unittest

from helpers import run_hook

GOOD = """The invoice run is ready.

1. Dana decides:      none
2. Dana does:         approve Friday's payment run
3. The AI does next:  none
4. Dana should know:  three suppliers changed bank details
5. Finished:          YES
"""


class CheckReport(unittest.TestCase):
    def reason(self, message, **extra):
        code, verdict, _ = run_hook("check_report.py", {"last_assistant_message": message, **extra})
        self.assertEqual(code, 0)
        if verdict:
            self.assertEqual(verdict["decision"], "block")
        return verdict["reason"] if verdict else None

    def test_a_good_report_passes(self):
        self.assertIsNone(self.reason(GOOD))
        self.assertIsNone(self.reason(GOOD.replace("1. Dana decides:", "**1. Dana decides:**")))
        self.assertIsNone(self.reason(GOOD.replace("YES", "Yes\n\n---")))
        self.assertIsNone(self.reason(GOOD.replace("three suppliers", "the I/O tests and the my-voice skill")))
        self.assertIsNone(self.reason(GOOD.replace("          YES", " NO, waiting for Dana's approval")))

    def test_ordinary_replies_are_left_alone(self):
        for text in ("You asked what I think. I'd wait.", "", "1. Open the file\n2. Save it", "Steps:\n5. Finished: yes"):
            self.assertIsNone(self.reason(text), text)

    def test_what_is_wrong_is_named(self):
        for change, expected in (
            (("4. Dana should know:  three suppliers changed bank details\n", ""), "missing '4."),
            (("1. Dana decides:      none", "1. Dana decides:"), "line 1 is empty"),
            (("approve Friday's", "you approve Friday's"), "says 'you'"),
            (("3. The AI does next:  none", "3. The AI does next: I'll send it"), "line 3 says 'I"),
            (("2. Dana does:", "2. Sam does:"), "different people"),
            (("YES", "NO"), "not what it's waiting for"),
            (("YES", "soon"), "YES or NO"),
            (("YES", "YES\n\nLet me know if that helps."), "after line 5"),
        ):
            self.assertIn(expected, self.reason(GOOD.replace(*change)) or "", change)

    def test_wrong_order(self):
        lines = GOOD.strip().splitlines()
        lines[2], lines[3] = lines[3], lines[2]
        self.assertIn("out of order", self.reason("\n".join(lines)))

    def test_quoted_words_are_allowed(self):
        self.assertIsNone(self.reason(GOOD.replace("three suppliers", 'the letter says "you owe us"; three suppliers')))

    def test_it_sends_a_reply_back_only_once(self):
        self.assertIsNone(self.reason(GOOD.replace("YES", "soon"), stop_hook_active=True))

    def test_unreadable_input_fails_open(self):
        for bad in ("not json", "[]", "{}"):
            self.assertEqual(run_hook("check_report.py", bad)[:2], (0, None))


if __name__ == "__main__":
    unittest.main()
