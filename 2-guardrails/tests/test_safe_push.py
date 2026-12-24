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
            "echo git push --force", "rg 'git push' -f", "git push --follow-tags", "git push --no-progress", "echo 'it is # not a comment' && git push",
            "git commit -m '#12 fix' && git push", "git push -o ci.skip origin my-branch", "git fetch -f", "",
        ):
            self.assertIsNone(safe_push.judge(command), command)

    def test_forced_pushes(self):
        for command in (
            "git push --force", "git push -f origin main", "git push --force-with-lease", "git push origin +main", "git push -uf origin x",
            "git -C /some/place push --force", "git -c a.b=c push -f", "cd x && git push --force", "git push \\\n  --force", "git.exe push -f",
            "git -C '' push --force", "git push -o '' --force", "git push --mirror", "npm test\ngit push -f", "git push --forc", "git push --mi", "git push --m", "git push --force-with-lease=main",
            "true # note\ngit push -f", "git commit -m '#12 fix' && git push --force", "echo a#b && git push -f", "echo \\# && git push -f",
            "FOO=1 git push -f", "GIT_DIR=/srv/git git push -f", "X=/bin/echo git push -f", "sudo -u git git push -f", "timeout 60 git push -f",
            "if true; then git push -f; fi", "{ git push -f; }", "! git push -f", "(git push -f)", "echo $(git push -f)",
            "bash <<EOF\ngit push --force\nEOF", "cat <<EOF | sh\ngit push -f\nEOF", "cat <<EOF\n$(git push --force)\nEOF", "cat <<< hi\ngit push -f\nhi",
        ):
            self.assertIn("forced", safe_push.judge(command) or "", command)

    def test_skipped_checks_and_hidden_results(self):
        for command in ("git push --no-verify", "git push --no-veri"):
            self.assertIn("skip the checks", safe_push.judge(command) or "", command)
        for command in ("git push | tail -3", "git push 2>&1 | tail -3", "git push origin x |& cat", "(git push) | tail"):
            self.assertIn("pipe", safe_push.judge(command) or "", command)

    def test_what_cannot_be_read_is_refused(self):
        for command in ("git push origin 'unclosed", "echo hi # it's fine\ngit push --force", "cat <<EOF > a\nDon't\nEOF\ngit push --force"):
            self.assertIn("can't be read", safe_push.judge(command) or "", command)
        self.assertIsNone(safe_push.judge("echo 'unclosed"))

    def test_known_limits(self):
        """What it gets wrong, in plain sight. The real lock belongs in GitHub."""
        for missed in ("sh -c 'git push --force'", 'echo "$(git push --force)"', "git my-force-push-alias", "g=push; git $g --force"):
            self.assertIsNone(safe_push.judge(missed), missed)
        for false_alarm in ("git push # never --force", "cat > notes.md <<'EOF'\nNever use git push --force here\nEOF"):
            self.assertIsNotNone(safe_push.judge(false_alarm), false_alarm)

    def test_the_hook_answers_the_way_claude_code_expects(self):
        code, verdict, _ = run_hook("safe_push.py", {"tool_name": "PowerShell", "tool_input": {"command": "git push -f"}})
        self.assertEqual((code, verdict["permissionDecision"]), (0, "deny"))
        _, verdict, _ = run_hook("safe_push.py", {"hook_event_name": "PreSkillShellCommand", "tool_name": "Bash", "tool_input": {"command": "git push -f"}})
        self.assertEqual((verdict["hookEventName"], verdict["permissionDecision"]), ("PreSkillShellCommand", "deny"))
        for bad in ("not json", "{}", {"tool_input": {"command": 'echo "unclosed'}}):
            self.assertEqual(run_hook("safe_push.py", bad)[:2], (0, None))


if __name__ == "__main__":
    unittest.main()
