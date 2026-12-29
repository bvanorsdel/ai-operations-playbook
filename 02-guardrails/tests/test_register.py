import contextlib
import datetime
import io
import json
import sys
import tempfile
import tomllib
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
import check_register  # noqa: E402
from check_register import check  # noqa: E402

TODAY = datetime.date(2027, 1, 1)


class Register(unittest.TestCase):
    def setUp(self):
        self.controls = tomllib.loads((ROOT / "control-register.toml").read_text(encoding="utf-8"))["control"]
        self.settings = json.loads((ROOT / "settings.example.json").read_text(encoding="utf-8"))

    def test_this_register_is_complete(self):
        self.assertEqual(check(self.controls, self.settings, [ROOT], TODAY), ([], []))

    def test_unregistered_hook_is_caught(self):
        errors, _ = check(self.controls[1:], self.settings, [ROOT], TODAY)
        self.assertEqual(errors, ["hooks/require_model.py: runs, but is not in the register"])

    def test_missing_reason_to_retire_is_caught(self):
        del self.controls[0]["retire_when"]
        errors, _ = check(self.controls, self.settings, [ROOT], TODAY)
        self.assertEqual(errors, ["require-model: missing 'retire_when'"])

    def test_quoted_review_date_is_caught(self):
        for value in ("2020-01-01", datetime.datetime(2020, 1, 1)):
            self.controls[0]["review_by"] = value
            errors, _ = check(self.controls, self.settings, [ROOT], TODAY)
            self.assertEqual(len(errors), 1)
            self.assertIn("must be a plain date", errors[0])

    def errors(self):
        return check(self.controls, self.settings, [ROOT], TODAY)[0]

    def test_both_ways_of_writing_a_command_are_read(self):
        hook = self.settings["hooks"]["PostToolUse"][0]["hooks"][0]
        hook["args"].append("--quiet")
        self.assertEqual(self.errors(), [])
        del hook["args"]
        for command in ('python3 "$CLAUDE_PROJECT_DIR/.claude/hooks/memory_budget.py"', 'python "${CLAUDE_PROJECT_DIR}/.claude/hooks/memory_budget.py" --input audit.py'):
            hook["command"] = command
            self.assertEqual(self.errors(), [], command)

    def test_a_lookalike_or_unreadable_command_is_caught(self):
        hook = self.settings["hooks"]["PostToolUse"][0]["hooks"][0]
        good = 'python3 "$CLAUDE_PROJECT_DIR/.claude/hooks/memory_budget.py"'
        for command, arguments in (
            (good.replace("hooks/", "other/"), None), (good.replace("hooks/", "hooks/new."), None), (good[:-1], None), (good + "; python3 other.py", None),
            (good + " || true", None), (good + "\npython3 other.py", None), ("pwsh -File hooks/new.ps1", None), ("python -m new_hook", None),
            ("bash", hook["args"]), ("python3", ["-m", "new_hook"]), ("python3", []), ("python3", ["${CLAUDE_PROJECT_DIR}/.claude/../memory_budget.py"]),
        ):
            hook["command"] = command
            hook.pop("args", None)
            if arguments is not None:
                hook["args"] = arguments
            self.assertTrue(any("cannot check" in e or "not in the register" in e for e in self.errors()), command)

    def test_protection_that_was_taken_out_is_caught(self):
        self.assertEqual(len(check(self.controls, {}, [ROOT], TODAY)[0]), len(self.controls))
        self.settings["disableAllHooks"] = True
        self.assertEqual(self.errors(), ["the settings switch every hook off"])

    def test_a_check_that_should_block_when_it_breaks(self):
        self.settings["hooks"]["PreToolUse"][1]["hooks"][0]["onFailure"] = "continue"
        self.assertIn("protect-production: should block", self.errors()[0])

    def test_switching_one_off_needs_a_reason(self):
        del self.settings["hooks"]["Stop"]
        self.assertEqual(self.errors(), ["check-report: is in the register, but nothing runs it"])
        next(c for c in self.controls if c["id"] == "check-report")["switched_off_because"] = "We write reports by hand."
        self.assertEqual(self.errors(), [])

    def test_the_example_settings_cover_what_the_page_says(self):
        hooks = self.settings["hooks"]
        production = [(event, group.get("matcher")) for event, groups in hooks.items() for group in groups if "protect_production" in str(group)]
        self.assertEqual(production, [("PreToolUse", "Bash|PowerShell|Monitor|mcp__.*"), ("PreSkillShellCommand", None)])
        self.assertEqual(hooks["PreToolUse"][0]["matcher"], "Agent|Task")
        self.assertIn("Edit(/.claude/settings*.json)", self.settings["permissions"]["ask"])

    def test_problems_make_the_command_fail(self):
        with tempfile.TemporaryDirectory() as folder, contextlib.redirect_stdout(io.StringIO()):
            path = Path(folder) / "settings.json"
            path.write_text("{}", encoding="utf-8")
            self.assertEqual(check_register.main(["--settings", str(path)]), 1)
            self.assertEqual(check_register.main([]), 0)

    def test_a_personal_settings_file_cannot_quietly_switch_everything_off(self):
        with tempfile.TemporaryDirectory() as folder, contextlib.redirect_stdout(io.StringIO()) as out:
            (Path(folder) / "settings.json").write_text(json.dumps(self.settings), encoding="utf-8")
            (Path(folder) / "settings.local.json").write_text('{"disableAllHooks": true}', encoding="utf-8")
            check_register.main(["--settings", str(Path(folder) / "settings.json")])
        self.assertIn("settings.local.json switches every hook off", out.getvalue())

    def test_missing_test_file_is_caught(self):
        self.controls[0]["test"] = "tests/nope.py"
        errors, _ = check(self.controls, self.settings, [ROOT], TODAY)
        self.assertEqual(errors, ["require-model: test 'tests/nope.py' does not exist"])

    def test_passed_review_date_is_reported_not_failed(self):
        errors, overdue = check(self.controls, self.settings, [ROOT], datetime.date(2028, 1, 1))
        self.assertEqual((errors, len(overdue)), ([], len(self.controls)))


if __name__ == "__main__":
    unittest.main()
