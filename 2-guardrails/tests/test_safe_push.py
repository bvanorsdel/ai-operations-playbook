import sys
import unittest

from helpers import HOOKS, run_hook

sys.path.insert(0, str(HOOKS))
import safe_push  # noqa: E402


class SafePush(unittest.TestCase):
    def test_ordinary_commands_pass(self):
        for command in (
            "git push", "git push -u origin my-branch", "git push origin my-branch && gh pr create", "npm test && git push",
            "git log | head", "git push; git status | head", 'git commit -m "no --force here" && git push', "echo git push | cat -n; true", "echo git push --force", "rg 'git push' -f",
            "cat > notes.md <<'EOF'\nNever use git push --force. Don't.\nEOF",
            "git push --follow-tags", "git push --no-progress", "git push # --force is never used here", "git push # it's fine", "git commit -m '#12 fix' && git push", "echo 'it is # not a comment' && git push",
            "git push -o ci.skip origin my-branch", "git fetch -f", "",
        ):
            self.assertIsNone(safe_push.judge(command), command)

    def test_forced_pushes(self):
        for command in (
            "git push --force", "git push -f origin main", "git push --force-with-lease", "git push origin +main", "git push -uf origin x",
            "git -C /some/place push --force", "git -c a.b=c push -f", "cd x && git push --force", "git push \\\n  --force", "git.exe push -f",
            "cat <<EOF > a\nDon't\nEOF\ngit push --force", "FOO=1 git push -f", "if true; then git push -f; fi", "{ git push -f; }", "! git push -f", "timeout 60 git push -f",
            "bash <<EOF\ngit push --force\nEOF", "cat <<EOF | sh\ngit push -f\nEOF", "cat <<< hi\ngit push -f\nhi", "sudo git push -f", "git push --mirror", "npm test\ngit push -f", "git push --forc", "git push --mi", "git push --force-with-lease=main",
            "echo hi # it's fine\ngit push --force", "true # note\ngit push -f", "git push --m",
            "git commit -m '#12 fix' && git push --force", 'git commit -m "#12 fix" && git push -f', "echo a#b && git push -f", "echo \\# && git push -f",
        ):
            self.assertIn("forced", safe_push.judge(command) or "", command)

    def test_skipped_checks_and_hidden_results(self):
        for command in ("git push --no-verify", "git push --no-veri"):
            self.assertIn("skip the checks", safe_push.judge(command) or "", command)
        for command in ("git push | tail -3", "git push 2>&1 | tail -3", "git push origin x |& cat", "(git push) | tail"):
            self.assertIn("pipe", safe_push.judge(command) or "", command)

    def test_a_push_that_cannot_be_read_is_refused(self):
        self.assertIn("can't be read", safe_push.judge("git push --force origin 'unclosed"))
        self.assertIsNone(safe_push.judge("echo 'unclosed"))

    def test_known_limits(self):
        """What it gets wrong, on purpose in plain sight. The real lock belongs in GitHub."""
        self.assertIsNone(safe_push.judge("sh -c 'git push --force'"))
        self.assertIsNone(safe_push.judge("git my-force-push-alias"))

    def test_the_hook_answers_the_way_claude_code_expects(self):
        code, verdict, _ = run_hook("safe_push.py", {"tool_name": "PowerShell", "tool_input": {"command": "git push -f"}})
        self.assertEqual((code, verdict["permissionDecision"]), (0, "deny"))
        for bad in ("not json", "{}", {"tool_input": {"command": 'echo "unclosed'}}):
            self.assertEqual(run_hook("safe_push.py", bad)[:2], (0, None))


if __name__ == "__main__":
    unittest.main()
