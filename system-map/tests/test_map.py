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

    def test_front_page_counts_are_true(self):
        readme = (HERE / "README.md").read_text(encoding="utf-8")
        self.assertIn(f"{len(self.floor_of)} parts and {len(self.links)} connections", readme)


if __name__ == "__main__":
    unittest.main()
