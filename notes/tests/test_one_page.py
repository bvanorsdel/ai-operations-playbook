"""The one-page summary is what an assistant reads first, so it mustn't point at pages that are gone or leave an example out.

Every example is linked by its page (/blob/), never its folder (/tree/). GitHub asks AI assistants not to open folder addresses.
"""
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent.parent
REPO = "https://github.com/bvanorsdel/ai-operations-playbook"
SITE = "https://bvanorsdel.github.io/ai-operations-playbook"
# Not an example. Its one page says where an example went, so that older links
# still lead somewhere. Due to be removed in February 2027, with the test below.
MOVED = "1-when-ai-should-ask"
PAGE = (ROOT / "notes" / "on-one-page.md").read_text(encoding="utf-8")
FRONT = (ROOT / "README.md").read_text(encoding="utf-8")


def addresses(text):
    return [found.rstrip(".,;:") for found in re.findall(r"https://[^\s)>\]]+", text)]


class OnePage(unittest.TestCase):
    def test_every_address_in_this_repo_leads_somewhere(self):
        ours = [a for a in addresses(PAGE) if a.startswith((REPO, SITE))]
        self.assertTrue(ours)
        for address in ours:
            if address.startswith(SITE):
                path = address[len(SITE):]
            else:
                kind, _, path = address[len(REPO):].lstrip("/").partition("/main")
                self.assertEqual(kind, "blob", address)
            target = ROOT / path.lstrip("/")
            self.assertTrue(target.is_file(), address)

    def test_no_link_depends_on_where_the_page_is_read(self):
        relative = [link for link in re.findall(r"\]\(([^)]+)\)", PAGE) if not link.startswith("https://")]
        self.assertEqual(relative, [])

    def test_every_example_and_page_is_named(self):
        wanted = [f"{REPO}/blob/main/{folder.name}/README.md" for folder in ROOT.iterdir()
                  if (folder / "README.md").is_file() and folder.name != MOVED
                  and (folder.name[0].isdigit() or folder.name == "system-map")]
        wanted += [f"{REPO}/blob/main/{page.relative_to(ROOT).as_posix()}"
                   for folder in ("notes", "tools") for page in sorted((ROOT / folder).glob("*.md"))
                   if page.name != "on-one-page.md"]
        self.assertGreaterEqual(len(wanted), 16)
        for address in wanted:
            self.assertIn(f"]({address})", PAGE)

    def test_the_old_folder_only_points_at_the_new_one(self):
        pages = [path.name for path in (ROOT / MOVED).iterdir() if not path.name.startswith((".", "__"))]
        self.assertEqual(pages, ["README.md"])
        self.assertIn("](../01-when-ai-should-ask/)", (ROOT / MOVED / "README.md").read_text(encoding="utf-8"))
        self.assertTrue((ROOT / "01-when-ai-should-ask" / "README.md").is_file())

    def test_the_counts_match_their_sources(self):
        map_page = (ROOT / "system-map" / "README.md").read_text(encoding="utf-8")
        parts = re.search(r"(\d+) parts and \d+ connections", map_page)[1]
        self.assertIn(f"A system with {parts} parts", PAGE)
        skills = len(list((ROOT / "06-factory-line" / "skills").glob("*/SKILL.md")))
        self.assertIn(f"{('Zero One Two Three Four Five Six Seven Eight Nine'.split())[skills]} skills", PAGE)
        hooks = len(list((ROOT / "02-guardrails" / "hooks").glob("*.py")))
        self.assertIn(f"{('Zero One Two Three Four Five Six Seven Eight Nine'.split())[hooks]} small scripts", PAGE)

    def test_front_page_prompts_start_from_this_page(self):
        prompts = re.findall(r"^```\n(.*?)^```", FRONT[FRONT.index("## Ask your own assistant"):FRONT.index("## Using these")], re.S | re.M)
        self.assertEqual(len(prompts), 4)
        for prompt in prompts:
            self.assertIn(f"{REPO}/blob/main/notes/on-one-page.md", prompt)
            self.assertIn("Don't install or run anything.", prompt)
            self.assertIn("say so and don't guess", prompt)


if __name__ == "__main__":
    unittest.main()
