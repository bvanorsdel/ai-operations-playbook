import tempfile
import unittest
from pathlib import Path

from helpers import run_hook


class MemoryBudget(unittest.TestCase):
    def edit(self, name, text, folder_name="notes"):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / folder_name / name
            path.parent.mkdir()
            path.write_bytes(text if isinstance(text, bytes) else text.encode("utf-8"))
            code, _, message = run_hook("memory_budget.py", {"tool_input": {"file_path": str(path)}})
        return code, message

    def test_within_budget_is_silent(self):
        self.assertEqual(self.edit("MEMORY.md", "- one short line\n"), (0, ""))

    def test_too_many_lines(self):
        code, message = self.edit("MEMORY.md", "- line\n" * 91)
        self.assertEqual(code, 2)
        self.assertIn("91 lines (limit 90)", message)

    def test_long_line_is_named(self):
        code, message = self.edit("MEMORY.md", "ok\n" + "x" * 221)
        self.assertEqual(code, 2)
        self.assertIn("line 2 has 221 characters", message)

    def test_too_many_bytes(self):
        code, message = self.edit("AGENTS.md", "x" * 27_001)
        self.assertEqual(code, 2)
        self.assertIn("27,001 bytes", message)

    def test_windows_line_endings_are_counted(self):
        code, _ = self.edit("AGENTS.md", ("x" * 88 + "\r\n") * 301)
        self.assertEqual(code, 2)

    def test_odd_names_and_bytes_do_not_hide_a_big_file(self):
        big = "x" * 27_001
        self.assertEqual(self.edit("claude.md", big)[0], 2)
        self.assertEqual(self.edit("AGENTS.md", b"\xff" + big.encode())[0], 2)
        self.assertEqual(self.edit("AGENTS.md", big, folder_name="r\u00e9sum\u00e9 \u65e5")[0], 2)

    def test_other_files_are_ignored(self):
        self.assertEqual(self.edit("notes.md", "x" * 50_000), (0, ""))

    def test_unreadable_input_fails_open(self):
        for bad in ("not json", "{}", {"tool_input": {"file_path": "/nowhere/MEMORY.md"}}):
            self.assertEqual(run_hook("memory_budget.py", bad)[0], 0)


if __name__ == "__main__":
    unittest.main()
