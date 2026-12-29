"""The site's page list is what a search engine reads to find every page, so it mustn't go stale.

Some AI assistants can't open a page from its address. They read the copy a search
engine has stored. A new site with nothing linking to it has no stored copy, so this
repo tells Google and Bing what's here: sitemap.xml lists every page of the site, and
two small files at the top level prove to them that the site is mine.

When a page is added, moved or removed, rebuild the list. It is built from the
files Git knows about, so add a new page to Git first:

    python notes/tests/test_sitemap.py --write

The rules below for which file becomes which address were checked against the live
site on 2026-12-28. They aren't checked again here, because a test shouldn't need
the internet. A list doesn't make a search engine store a page. It only asks.
"""
import os
import re
import subprocess
import sys
import unittest
import xml.etree.ElementTree as ET
from pathlib import Path
from urllib.parse import quote
from xml.sax.saxutils import escape

ROOT = Path(__file__).resolve().parent.parent.parent
SITE = "https://bvanorsdel.github.io/ai-operations-playbook/"
LIST = ROOT / "sitemap.xml"
SCHEMA = "http://www.sitemaps.org/schemas/sitemap/0.9"
GOOGLE = "google9953a09a52bd555b.html"
BING = "BingSiteAuth.xml"
# The site doesn't publish the first, and the proof file isn't a page for readers. The
# last only says where an example moved to, and it's due to be removed in February 2027.
LEFT_OUT = {"CONTRIBUTING.md", GOOGLE, "1-when-ai-should-ask/README.md"}
SKIP = {"node_modules", "__pycache__", "venv"}


def files():
    """The files Git knows about, so a note or a download of your own in this folder never ends up in the list."""
    try:
        known = subprocess.run(["git", "ls-files", "-z"], cwd=ROOT, capture_output=True, check=True).stdout
        return [path for path in known.decode("utf-8").split("\0") if path and (ROOT / path).is_file()]
    except (OSError, subprocess.CalledProcessError):
        pass
    # A copy without Git, such as a downloaded zip: take what's on the disk.
    found = []
    for folder, folders, names in os.walk(ROOT):
        folders[:] = [name for name in folders if not name.startswith(".") and name not in SKIP]
        found += [(Path(folder) / name).relative_to(ROOT).as_posix() for name in names]
    return found


def pages(paths):
    """The addresses the site serves for these files, without the site's own address."""
    fronts = ("index.html", "index.md")
    has_demo = {path.rpartition("/")[0] for path in paths if path.rpartition("/")[2] in fronts}
    served = set()
    for path in paths:
        folder, _, name = path.rpartition("/")
        home = f"{folder}/" if folder else ""
        # The site doesn't publish folders whose names start with a dot.
        if path in LEFT_OUT or any(part.startswith(".") for part in path.split("/")):
            continue
        if name in fronts:
            served.add(home)
        elif name == "README.md":
            # A folder's write-up is its front page, unless a demo page already is.
            if folder not in has_demo:
                served.add(home)
        elif name.endswith(".md"):
            served.add(path[:-len(".md")] + ".html")
        elif name.endswith((".html", ".pdf")):
            served.add(path)
    return sorted(served)


def build(paths):
    lines = ['<?xml version="1.0" encoding="UTF-8"?>', f'<urlset xmlns="{SCHEMA}">']
    lines += [f"  <url><loc>{escape(SITE + quote(page))}</loc></url>" for page in pages(paths)]
    return "\n".join(lines + ["</urlset>"]) + "\n"


class Rules(unittest.TestCase):
    def test_a_write_up_is_its_folders_front_page(self):
        self.assertEqual(pages(["README.md", "a/README.md", "a/notes.md"]), ["", "a/", "a/notes.html"])

    def test_a_demo_page_takes_the_front_page_from_the_write_up(self):
        self.assertEqual(pages(["a/README.md", "a/index.html", "a/page.js"]), ["a/"])
        self.assertEqual(pages(["b/README.md", "b/index.md"]), ["b/"])

    def test_a_page_and_its_built_copy_are_listed_once(self):
        self.assertEqual(pages(["a/guide.md", "a/guide.html", "a/guide.pdf"]), ["a/guide.html", "a/guide.pdf"])

    def test_code_data_and_the_left_out_files_are_not_pages(self):
        self.assertEqual(pages(["run.py", "a/data.json", "LICENSE", BING, *LEFT_OUT]), [])
        self.assertEqual(pages([".github/template.md", "a/.hidden/page.md"]), [])

    def test_a_space_in_a_name_is_written_the_way_an_address_needs(self):
        self.assertIn(f"<loc>{SITE}a/START%20HERE.html</loc>", build(["a/START HERE.md"]))


class TheList(unittest.TestCase):
    def test_it_matches_the_pages_in_the_repo(self):
        self.assertTrue(LIST.is_file(), "sitemap.xml is missing")
        self.assertEqual(LIST.read_text(encoding="utf-8"), build(files()),
                         "sitemap.xml is out of date. Add any new page to Git first, "
                         "then run: python notes/tests/test_sitemap.py --write")

    def test_a_search_engine_can_read_it(self):
        listed = [loc.text for loc in ET.parse(LIST).getroot().iter(f"{{{SCHEMA}}}loc")]
        self.assertGreater(len(listed), 20)
        self.assertEqual(len(listed), len(set(listed)))
        self.assertIn(SITE, listed)
        self.assertIn(SITE + "notes/on-one-page.html", listed)
        for address in listed:
            self.assertTrue(address.startswith(SITE), address)
            self.assertNotIn(" ", address)


class Proof(unittest.TestCase):
    """Google and Bing check these files again from time to time. Remove one and I lose that search engine's tools for this site."""

    def test_googles_file_says_what_google_asked_for(self):
        self.assertEqual((ROOT / GOOGLE).read_text(encoding="utf-8").strip(), f"google-site-verification: {GOOGLE}")

    def test_bings_file_holds_one_code(self):
        codes = [user.text for user in ET.parse(ROOT / BING).getroot().iter("user")]
        self.assertEqual(len(codes), 1)
        self.assertRegex(codes[0], r"^[0-9A-F]{32}$")


if __name__ == "__main__":
    if sys.argv[1:] == ["--write"]:
        LIST.write_text(build(files()), encoding="utf-8", newline="\n")
        print(f"Wrote {len(re.findall('<loc>', LIST.read_text(encoding='utf-8')))} pages to sitemap.xml")
    else:
        unittest.main()
