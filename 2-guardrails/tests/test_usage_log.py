import datetime
import json
import sys
import tempfile
import unittest
from pathlib import Path

from helpers import HOOKS, run_hook

sys.path.insert(0, str(HOOKS.parent))
import usage_report  # noqa: E402


class UsageLog(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.log = Path(folder.name) / "deep" / "log.jsonl"

    def entries(self):
        return [json.loads(line) for line in self.log.read_text(encoding="utf-8").splitlines()] if self.log.is_file() else []

    def test_a_skill_is_logged_without_what_was_asked(self):
        run_hook("usage_log.py", {"tool_name": "Skill", "tool_input": {"skill": "close-out", "args": "private words"}}, USAGE_LOG=str(self.log))
        self.assertEqual([(e["kind"], e["name"]) for e in self.entries()], [("skill", "close-out")])
        self.assertNotIn("private", self.log.read_text(encoding="utf-8"))

    def test_a_skill_someone_typed_is_logged_too(self):
        run_hook("usage_log.py", {"hook_event_name": "UserPromptExpansion", "command_name": "/close-out", "prompt": "private words"}, USAGE_LOG=str(self.log))
        self.assertEqual([(e["kind"], e["name"]) for e in self.entries()], [("skill", "close-out")])

    def test_checks_report_when_they_step_in(self):
        stopped = {
            "require_model.py": {"tool_input": {}}, "safe_push.py": {"tool_input": {"command": "git push -f"}},
            "check_report.py": {"last_assistant_message": "1. Dana decides: none\n2. Dana does: none\n3. The AI does next: none"},
        }
        for hook, event in stopped.items():
            run_hook(hook, event, USAGE_LOG=str(self.log))
        self.assertEqual({e["name"] for e in self.entries()}, {"require-model", "safe-push", "check-report"})

    def test_other_tools_and_bad_input_are_ignored(self):
        for event in ({"tool_name": "Bash", "tool_input": {"skill": "x"}}, "not json", {"tool_name": "Skill"}):
            self.assertEqual(run_hook("usage_log.py", event, USAGE_LOG=str(self.log))[0], 0)
        self.assertEqual(self.entries(), [])

    def test_a_log_that_cannot_be_written_never_stops_a_check(self):
        code, verdict, _ = run_hook("safe_push.py", {"tool_input": {"command": "git push -f"}}, USAGE_LOG=str(self.log.parent.parent))
        self.assertEqual(verdict["permissionDecision"], "deny")

    def test_the_report_counts_and_shows_what_never_ran(self):
        now = datetime.datetime.now(datetime.timezone.utc)
        self.log.parent.mkdir()
        rows = [("skill", "close-out", 1), ("skill", "close-out", 2), ("skill", "old", 99), ("stopped", "safe-push", 1)]
        text = "\n".join(json.dumps({"when": (now - datetime.timedelta(days=d)).isoformat(), "kind": k, "name": n}) for k, n, d in rows)
        self.log.write_text(text + "\nbroken line\n", encoding="utf-8")
        entries, bad = usage_report.read(self.log, now - datetime.timedelta(days=30))
        self.assertEqual((len(entries), bad), (3, 1))
        report = usage_report.report(entries, {"skill": {"close-out", "review-loop"}, "stopped": {"require-model"}})
        self.assertRegex(report, r"close-out +2 ")
        self.assertRegex(report, r"review-loop +0 +never")
        self.assertRegex(report, r"require-model +0 +never")


if __name__ == "__main__":
    unittest.main()
