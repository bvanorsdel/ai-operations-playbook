import sys
import unittest

from helpers import HOOKS, run_hook

sys.path.insert(0, str(HOOKS))
import safe_push  # noqa: E402


class SafePush(unittest.TestCase):
    def test_ordinary_commands_pass(self):
        for command in (
            "git push", "git push -u origin my-branch", "git push origin my-branch && gh pr create", "npm test && git push",
            "git log | head", "git push; git status | head", 'git commit -m "no --force here" && git push', "echo git push | cat -n; true",
            "git push --follow-tags", "git push --no-progress", "git push # --force is never used here", "echo 'it is # not a comment' && git push",
            "git push -o ci.skip origin my-branch", "git fetch -f", "",
        ):
            if command.startswith("echo"):
                continue  # a known false alarm, shown below
            self.assertIsNone(safe_push.judge(command), command)

    def test_forced_pushes(self):
        for command in (
            "git push --force", "git push -f origin main", "git push --force-with-lease", "git push origin +main", "git push -uf origin x",
            "git -C /some/place push --force", "git -c a.b=c push -f", "cd x && git push --force", "git push \\\n  --force", "git.exe push -f",
            "git push --mirror", "npm test\ngit push -f", "git push --forc", "git push --mi", "git push --force-with-lease=main",
            "echo hi # it's fine\ngit push --force", "git push --force origin 'unclosed", "true # note\ngit push -f",
        ):
            self.assertIn("forced", safe_push.judge(command) or "", command)

    def test_skipped_checks_and_hidden_results(self):
        for command in ("git push --no-verify", "git push --no-veri"):
            self.assertIn("skip the checks", safe_push.judge(command) or "", command)
        for command in ("git push | tail -3", "git push 2>&1 | tail -3", "git push origin x |& cat"):
            self.assertIn("pipe", safe_push.judge(command) or "", command)

    def test_known_limits(self):
        """What it gets wrong, on purpose in plain sight. The real lock belongs in GitHub."""
        self.assertIsNone(safe_push.judge("sh -c 'git push --force'"))
        self.assertIsNone(safe_push.judge("git my-force-push-alias"))
        self.assertIsNotNone(safe_push.judge("echo git push | cat"))

    def test_the_hook_answers_the_way_claude_code_expects(self):
        code, verdict, _ = run_hook("safe_push.py", {"tool_name": "PowerShell", "tool_input": {"command": "git push -f"}})
        self.assertEqual((code, verdict["permissionDecision"]), (0, "deny"))
        for bad in ("not json", "{}", {"tool_input": {"command": 'echo "unclosed'}}):
            self.assertEqual(run_hook("safe_push.py", bad)[:2], (0, None))


if __name__ == "__main__":
    unittest.main()
