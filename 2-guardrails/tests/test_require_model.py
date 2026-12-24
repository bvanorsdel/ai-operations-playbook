import unittest

from helpers import run_hook


def helper(**request):
    return {"tool_name": "Agent", "tool_input": request}


class RequireModel(unittest.TestCase):
    def decision(self, event):
        code, verdict, _ = run_hook("require_model.py", event)
        self.assertEqual(code, 0)
        return verdict and verdict["permissionDecision"]

    def test_no_model_is_refused_with_the_choices(self):
        _, verdict, _ = run_hook("require_model.py", helper(description="find a file"))
        self.assertEqual(verdict["permissionDecision"], "deny")
        self.assertIn("sonnet", verdict["permissionDecisionReason"])

    def test_blank_model_is_refused(self):
        self.assertEqual(self.decision(helper(model="  ")), "deny")
        self.assertEqual(self.decision(helper(model=True)), "deny")

    def test_unlisted_model_is_refused(self):
        for model in ("default", "inherit", "sonet", "sonnettypo", "my-opus"):
            self.assertEqual(self.decision(helper(model=model)), "deny", model)

    def test_named_model_passes(self):
        for model in ("sonnet", " Opus ", "claude-haiku-5-5", "claude-opus-5-6[1m]"):
            self.assertIsNone(self.decision(helper(model=model)), model)

    def test_premium_model_needs_a_reason(self):
        self.assertEqual(self.decision(helper(model="fable", description="look around")), "deny")
        self.assertEqual(self.decision(helper(model="claude-fable-5-2", description="reason:")), "deny")
        self.assertEqual(self.decision(helper(model="fable", description="reason: .")), "deny")
        self.assertIsNone(self.decision(helper(model="fable", description="reason: security design review")))

    def test_helper_with_a_fixed_model_passes(self):
        self.assertIsNone(self.decision(helper(subagent_type="fork")))
        self.assertIsNone(self.decision(helper(subagent_type="statusline-setup")))
        self.assertEqual(self.decision(helper(subagent_type="statusline-setup", model="fable")), "deny")

    def test_unreadable_input_fails_open(self):
        for bad in ("not json", "[]", ""):
            self.assertIsNone(self.decision(bad))


if __name__ == "__main__":
    unittest.main()
