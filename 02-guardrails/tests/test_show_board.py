import tempfile
import unittest
from pathlib import Path

from helpers import run_hook


class ShowBoard(unittest.TestCase):
    def show(self, text):
        with tempfile.TemporaryDirectory() as folder:
            if text is not None:
                (Path(folder) / "BOARD.md").write_text(text, encoding="utf-8")
            code, shown, _ = run_hook("show_board.py", {}, CLAUDE_PROJECT_DIR=folder)
        self.assertEqual(code, 0)
        return shown

    def test_the_top_is_shown(self):
        shown = self.show("".join(f"- item {n}é\n" for n in range(40)))
        self.assertIn("item 29é", shown)
        self.assertNotIn("item 30", shown)
        self.assertIn("10 more lines", shown)

    def test_no_board_no_message(self):
        self.assertIsNone(self.show(None))
        self.assertIsNone(self.show(""))


if __name__ == "__main__":
    unittest.main()
