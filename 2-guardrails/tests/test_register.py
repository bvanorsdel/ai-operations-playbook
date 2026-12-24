import datetime
import json
import sys
import tomllib
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from check_register import check  # noqa: E402

TODAY = datetime.date(2027, 1, 1)


class Register(unittest.TestCase):
    def setUp(self):
        self.controls = tomllib.loads((ROOT / "control-register.toml").read_text(encoding="utf-8"))["control"]
        self.settings = json.loads((ROOT / "settings.example.json").read_text(encoding="utf-8"))

    def test_this_register_is_complete(self):
        self.assertEqual(check(self.controls, self.settings, ROOT, TODAY), ([], []))

    def test_unregistered_hook_is_caught(self):
        errors, _ = check(self.controls[1:], self.settings, ROOT, TODAY)
        self.assertEqual(errors, ["hooks/require_model.py: runs, but is not in the register"])

    def test_missing_reason_to_retire_is_caught(self):
        del self.controls[0]["retire_when"]
        errors, _ = check(self.controls, self.settings, ROOT, TODAY)
        self.assertEqual(errors, ["require-model: missing 'retire_when'"])

    def test_quoted_review_date_is_caught(self):
        for value in ("2020-01-01", datetime.datetime(2020, 1, 1)):
            self.controls[0]["review_by"] = value
            errors, _ = check(self.controls, self.settings, ROOT, TODAY)
            self.assertEqual(len(errors), 1)
            self.assertIn("must be a plain date", errors[0])

    def test_only_the_script_itself_counts(self):
        hook = self.settings["hooks"]["PostToolUse"][0]["hooks"][0]
        hook["command"] += " --input audit.py"
        self.assertEqual(check(self.controls, self.settings, ROOT, TODAY)[0], [])

    def test_a_lookalike_or_unreadable_command_is_caught(self):
        hook = self.settings["hooks"]["PostToolUse"][0]["hooks"][0]
        for command in (
            'python3 "$CLAUDE_PROJECT_DIR/.claude/other/memory_budget.py"',
            'python3 "$CLAUDE_PROJECT_DIR/.claude/hooks/new.memory_budget.py"',
            "pwsh -File hooks/new.ps1",
            "python -m new_hook",
            hook["command"] + "; python3 other.py",
            hook["command"] + " || true",
            hook["command"] + "\npython3 other.py",
        ):
            hook["command"] = command
            self.assertEqual(len(check(self.controls, self.settings, ROOT, TODAY)[0]), 1, command)

    def test_missing_test_file_is_caught(self):
        self.controls[0]["test"] = "tests/nope.py"
        errors, _ = check(self.controls, self.settings, ROOT, TODAY)
        self.assertEqual(errors, ["require-model: test 'tests/nope.py' does not exist"])

    def test_passed_review_date_is_reported_not_failed(self):
        errors, overdue = check(self.controls, self.settings, ROOT, datetime.date(2028, 1, 1))
        self.assertEqual((errors, len(overdue)), ([], len(self.controls)))


if __name__ == "__main__":
    unittest.main()
