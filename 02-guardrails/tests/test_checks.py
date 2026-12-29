import contextlib
import io
import json
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "checks"))
import doc_links  # noqa: E402
import instruction_size  # noqa: E402
import ratchet  # noqa: E402


class Checks(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.root = Path(folder.name)

    def write(self, name, text):
        path = self.root / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")

    def run_quietly(self, function, *arguments):
        with contextlib.redirect_stdout(io.StringIO()) as out:
            code = function(*arguments)
        return code, out.getvalue()

    def test_instruction_files_are_found_and_measured(self):
        self.write("CLAUDE.md", "short")
        self.write("deep/AGENTS.md", "x" * 27_001)
        self.write("node_modules/x/AGENTS.md", "x" * 99_999)
        code, out = self.run_quietly(instruction_size.main, [str(self.root)])
        self.assertEqual(code, 1)
        self.assertIn("FAIL  deep/AGENTS.md", out)
        self.assertIn("2 instruction files, 1 too big", out)

    def ratchet(self, count, *more):
        return self.run_quietly(ratchet.main, ["warnings", str(count), "--file", str(self.root / "ratchet.json"), *more])[0]

    def test_the_ratchet_only_goes_down(self):
        self.assertEqual(self.ratchet(10), 1)  # nothing saved yet
        self.assertEqual(self.ratchet(10, "--save"), 0)
        self.assertEqual([self.ratchet(n) for n in (10, 9, 11)], [0, 0, 1])
        self.assertEqual(self.ratchet(12, "--save"), 1)
        self.assertEqual(self.ratchet(8, "--save"), 0)
        self.assertEqual(json.loads((self.root / "ratchet.json").read_text(encoding="utf-8")), {"warnings": 8})

    def test_dead_links(self):
        self.write("guide/two words.md", "# The plan: part one\n\n## Same\n\n## Same\n")
        self.write("README.md", "\n".join((
            "# Top", "[ok](guide/two%20words.md#the-plan-part-one)", "[ok](guide/two%20words.md#same-1)", "[ok](#top)", "[web](https://example.com/x)",
            "[folder](guide/)", "`[code](nope.md)`", "```", "[code](nope.md)", "```", "[bad](gone.md)", "[bad](guide/Two%20Words.md)", "[ok](guide/ 'a title')", "![bad](gone.png)", "[bad](#nowhere)", "[bad](guide/two%20words.md#same-2)")))
        dead = doc_links.dead_links(self.root)
        self.assertEqual(len(dead), 5, dead)

    def test_this_repo_has_no_dead_links(self):
        self.assertEqual(doc_links.dead_links(Path(__file__).resolve().parents[2]), [])


if __name__ == "__main__":
    unittest.main()
