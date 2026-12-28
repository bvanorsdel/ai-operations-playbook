"""The map is only useful if it hangs together: every link, row and tour step has to name something that exists."""
import json
import re
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent.parent


def load():
    text = (HERE / "map-data.js").read_text(encoding="utf-8")
    return json.loads(re.fullmatch(r"\s*window\.MAP = (\{.*\});\s*", text, re.S)[1])


class MapData(unittest.TestCase):
    def setUp(self):
        self.map = load()
        self.floor_of = {p[0]: p[1] for p in self.map["parts"]}
        self.links = [link[0] for link in self.map["links"]]

    def test_names_are_unique(self):
        ids, names = [p[0] for p in self.map["parts"]], [p[2] for p in self.map["parts"]]
        self.assertEqual(len(ids), len(set(ids)))
        self.assertEqual(len(names), len(set(names)))
        self.assertEqual(len(self.links), len(set(self.links)))

    def test_every_part_stands_somewhere_once(self):
        placed = [(part, floor) for floor, rows in self.map["rows"].items() for row in rows for part in row]
        placed += [(part, "out") for part in self.map["outside"]]
        self.assertEqual(sorted(placed), sorted(self.floor_of.items()))

    def test_links_join_real_parts(self):
        for link, kind, why in self.map["links"]:
            start, end = link.split(">")
            self.assertIn(start, self.floor_of, link)
            self.assertIn(end, self.floor_of, link)
            self.assertIn(kind, ("calls", "signal"), link)
            self.assertTrue(why, link)

    def test_every_part_is_connected(self):
        used = {part for link in self.links for part in link.split(">")}
        self.assertEqual(set(self.floor_of) - used, set())

    def test_tours_use_drawn_links(self):
        for tour in self.map["tours"]:
            for step in tour["steps"]:
                self.assertTrue(step["l"], step["t"])
                for link in step["l"]:
                    self.assertIn(link, self.links, step["t"])

    def test_states_are_explained(self):
        for part in self.map["parts"]:
            self.assertTrue(part[4] == "" or part[4] in self.map["states"], part[0])

    def test_every_floor_can_be_drawn(self):
        # map.js has a shape, and map.css a color, for exactly these.
        known = ["people", "shop", "door", "flow", "work", "data", "out"]
        self.assertEqual([f["id"] for f in self.map["floors"]], known)
        self.assertEqual(set(self.floor_of.values()) - set(known), set())
        for floor in self.map["floors"]:
            self.assertEqual(floor["y"] is None, floor["id"] == "out")

    def test_outside_parts_have_a_place(self):
        for part, at in self.map["outside"].items():
            self.assertEqual([type(n) in (int, float) for n in at], [True] * 3, part)

    def test_nothing_is_blank(self):
        for part in self.map["parts"]:
            self.assertTrue(part[2] and part[3], part[0])
        self.assertTrue(self.map["tours"])
        for tour in self.map["tours"]:
            self.assertTrue(tour["name"] and tour["steps"], tour["id"])
            for step in tour["steps"]:
                self.assertTrue(step["t"] and step["b"], tour["id"])

    def test_the_repo_front_page_agrees(self):
        outside = len(self.map["outside"])
        front = (HERE.parent / "README.md").read_text(encoding="utf-8")
        self.assertIn(f"{len(self.floor_of)} parts: {len(self.floor_of) - outside} on six floors, and {outside} outside", front)

    def test_a_reader_without_scripts_gets_the_same_counts(self):
        outside = len(self.map["outside"])
        page = (HERE / "index.html").read_text(encoding="utf-8")
        plain = re.search(r"<noscript>(.*?)</noscript>", page, re.S)[1]
        self.assertIn(f"{len(self.floor_of)} parts: {len(self.floor_of) - outside} on six floors, and {outside} outside", plain)

    def test_the_page_only_says_it_failed_when_it_has(self):
        """A reader that ignores `hidden`, such as an AI assistant, would take the message as true."""
        page = (HERE / "index.html").read_text(encoding="utf-8")
        self.assertIn('<p id="broken" hidden></p>', page)
        self.assertNotIn("couldn't", page)
        self.assertIn("The 3D model couldn't start in this browser.", (HERE / "map.js").read_text(encoding="utf-8"))

    def test_front_page_counts_are_true(self):
        readme = (HERE / "README.md").read_text(encoding="utf-8")
        self.assertIn(f"{len(self.floor_of)} parts and {len(self.links)} connections", readme)


if __name__ == "__main__":
    unittest.main()
