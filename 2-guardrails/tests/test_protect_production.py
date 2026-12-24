import json
import tempfile
import unittest
from pathlib import Path

from helpers import HOOKS, run_hook

SQL = "mcp__database__execute_sql"


def call(tool=SQL, mode="default", **request):
    return {"tool_name": tool, "permission_mode": mode, "tool_input": request}


class ProtectProduction(unittest.TestCase):
    def decision(self, event, **env):
        code, verdict, _ = run_hook("protect_production.py", event, **env)
        self.assertEqual(code, 0)
        return verdict and verdict["permissionDecision"]

    def test_practice_system_is_left_alone(self):
        self.assertIsNone(self.decision(call(project_id="example-practice")))
        self.assertIsNone(self.decision(call(mode="bypassPermissions", project_id="example-practice")))

    def test_a_command_run_while_a_skill_loads_is_refused(self):
        event = {"hook_event_name": "PreSkillShellCommand", "tool_name": "Bash", "tool_input": {"command": "psql -h example-live"}}
        code, verdict, _ = run_hook("protect_production.py", event)
        self.assertEqual((code, verdict["permissionDecision"], verdict["hookEventName"]), (0, "deny", "PreSkillShellCommand"))

    def test_a_typed_command_that_cannot_be_read_is_blocked(self):
        for request in ({}, [], {"command": ""}, {"command": ["psql"]}, None):
            self.assertEqual(run_hook("protect_production.py", {"tool_name": "Bash", "tool_input": request})[0], 2, request)

    def test_every_listed_database_program_is_noticed(self):
        for command in ("PSQL -c x", "pg_dump x", "pg_restore x", "mysql -e x", "sqlcmd -Q x", "x postgres://a", "x postgresql://a"):
            self.assertEqual(self.decision(call(tool="Bash", command=command)), "ask", command)

    def test_live_system_asks_when_a_person_is_present(self):
        self.assertEqual(self.decision(call(project_id="example-live")), "ask")

    def test_live_system_is_refused_when_nobody_is_present(self):
        for mode in ("bypassPermissions", "dontAsk"):
            self.assertEqual(self.decision(call(mode=mode, project_id="example-live")), "deny")
        self.assertEqual(self.decision(call(project_id="example-live"), AGENT_UNATTENDED="1"), "deny")

    def test_unknown_target_counts_as_live(self):
        self.assertEqual(self.decision(call()), "ask")
        self.assertEqual(self.decision(call(mode="dontAsk", project_id="never-heard-of-it")), "deny")

    def test_other_tools_are_not_judged(self):
        self.assertIsNone(self.decision(call(tool="mcp__database__list_tables")))
        self.assertIsNone(self.decision(call(tool="mcp__calendar__create_event")))

    def test_unknown_action_counts_as_a_write(self):
        event = call(tool="mcp__database__brand_new_action", project_id="example-live")
        self.assertEqual(self.decision(event), "ask")
        self.assertEqual(self.decision({**event, "permission_mode": "dontAsk"}), "deny")

    def test_naming_the_practice_system_does_not_excuse_an_unlisted_action(self):
        for action in ("merge_branch", "extra__list_tables"):
            event = call(tool=f"mcp__database__{action}", project_id="example-practice")
            self.assertEqual(self.decision(event), "ask", action)

    def test_any_tool_that_runs_a_command_is_judged(self):
        self.assertEqual(self.decision(call(tool="Monitor", command="psql -h example-live")), "ask")

    def test_a_stray_command_field_does_not_skip_the_target_check(self):
        self.assertEqual(self.decision(call(project_id="example-live", command="hello")), "ask")

    def test_wording_in_a_shell_command_never_proves_it_is_safe(self):
        for command in (
            "psql postgres://example-live/db",
            "psql postgres://example-practice/db",
            'psql "$DATABASE_URL" # example-practice',
            "psql postgres://example-practice.elsewhere.example/db",
            "psql -h somewhere-else -c 'select 1 as example-practice'",
        ):
            event = call(tool="Bash", command=command)
            self.assertEqual(self.decision(event), "ask", command)
            self.assertEqual(self.decision({**event, "permission_mode": "dontAsk"}), "deny", command)

    def test_practice_target_must_match_exactly(self):
        for target in ("example-practice-2", "Example-Practice", " example-practice", ["example-practice"]):
            self.assertEqual(self.decision(call(project_id=target)), "ask", target)

    def test_shell_without_a_database_client_is_not_judged(self):
        self.assertIsNone(self.decision(call(tool="Bash", command="grep example-live notes.md")))

    def test_known_limits_get_through(self):
        # Kept as a test so nobody mistakes this check for a security boundary.
        for command in (
            "python nightly_update.py",  # a script that connects by itself
            "p''sql -h example-live",  # a disguised name
            "some-other-client -h example-live",  # a client missing from the list
        ):
            self.assertIsNone(self.decision(call(tool="Bash", command=command, mode="dontAsk")), command)
        # the same database, connected a second time under a name nobody listed
        self.assertIsNone(self.decision(call(tool="mcp__database-2__execute_sql", project_id="example-live", mode="dontAsk")))

    def test_fails_closed(self):
        for bad in ("not json", "[]", "{}", ""):
            code, _, message = run_hook("protect_production.py", bad)
            self.assertEqual(code, 2)
            self.assertIn("blocked", message)

    def test_missing_or_broken_settings_fail_closed(self):
        with tempfile.TemporaryDirectory() as folder:
            broken = Path(folder) / "broken.json"
            missing = Path(folder) / "missing.json"
            good = json.loads((HOOKS / "protect_production.json").read_text(encoding="utf-8"))
            mistakes = [
                {"guarded_servers": "database"},
                {"guarded_servers": []},
                {"practice_targets": "example-practice"},
                {"practice_targets": [None]},
                {"target_field": ""},
                {"read_actions": ["execute_sql"]},
            ]
            event = call(project_id="example-live", mode="dontAsk")
            self.assertEqual(run_hook("protect_production.py", event, PROTECT_CONFIG=str(missing))[0], 2)
            for mistake in mistakes:
                broken.write_text(json.dumps({**good, **mistake}), encoding="utf-8")
                code, _, _ = run_hook("protect_production.py", event, PROTECT_CONFIG=str(broken))
                self.assertEqual(code, 2, mistake)


if __name__ == "__main__":
    unittest.main()
