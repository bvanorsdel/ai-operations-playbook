"""The board is only worth trusting if it never hides a line, never ticks a box, and never sends your file anywhere."""
import json
import os
import re
import shutil
import subprocess
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent.parent
NODE = shutil.which("node")
DAY = "2027-01-15"
TRACKER = {"exported": "2027-01-14", "closed": ["Done", "Canceled"], "issues": {"TP-1": "In progress", "TP-2": "Done"}}


def js(fn, *args):
    done = subprocess.run([NODE, "tests/harness.js"], cwd=HERE, input=json.dumps({"fn": fn, "args": args}),
                          capture_output=True, text=True, encoding="utf-8", timeout=60)
    if done.returncode:
        raise AssertionError(done.stderr)
    return json.loads(done.stdout)


def card(*lines, section="Now", ticked=False, title="A card"):
    """One card under one heading, as the text of a task file."""
    body = "".join(f"  - {line}\n" for line in lines)
    return f"# Tasks\n\n## {section}\n\n- [{'x' if ticked else ' '}] **{title}** #ops\n{body}"


GOOD = ("owner: agent", "status: in-progress", "goal: Something is better", "next: Do the next thing")


def flags(text, tracker=None, today=DAY):
    return [flag["text"] for found in js("check", text, tracker, today)["cards"] for flag in found["flags"]]


class NeedsNode(unittest.TestCase):
    def setUp(self):
        if NODE:
            return
        if os.environ.get("CI"):
            self.fail("Node is needed to test the board, and it wasn't found.")
        self.skipTest("Node isn't installed, so the board's own logic wasn't tested.")


class TheSample(NeedsNode):
    def test_the_check_prints_what_the_page_says_it_prints(self):
        done = subprocess.run([NODE, "check.js", "TASKS.md", "tracker.json", "--today", DAY], cwd=HERE,
                              capture_output=True, text=True, encoding="utf-8", timeout=60)
        shown = re.search(r"node check\.js TASKS\.md tracker\.json --today 2027-01-15\n```\n\n```\n(.*?)```", (HERE / "README.md").read_text(encoding="utf-8"), re.S)[1]
        self.assertEqual(done.stdout, shown)
        self.assertEqual(done.returncode, 1)

    def test_the_page_shows_the_same_file_the_folder_holds(self):
        text = (HERE / "sample.js").read_text(encoding="utf-8")
        sample = json.loads(re.fullmatch(r"window\.SAMPLE = (\{.*\});\s*", text, re.S)[1])
        self.assertEqual(sample["tasks"], (HERE / "TASKS.md").read_text(encoding="utf-8").replace("\r\n", "\n"))
        self.assertEqual(sample["tracker"], json.loads((HERE / "tracker.json").read_text(encoding="utf-8")))
        self.assertEqual(sample["today"], DAY)

    def test_the_sample_follows_its_own_rules_except_where_it_means_not_to(self):
        result = js("check", (HERE / "TASKS.md").read_text(encoding="utf-8"), json.loads((HERE / "tracker.json").read_text(encoding="utf-8")), DAY)
        self.assertEqual((result["problems"], result["mismatches"], result["notices"]), (1, 3, []))
        self.assertEqual(result["sections"], ["Now", "Agent queue", "Waiting on", "Done"])


class TheFile(NeedsNode):
    def test_a_card_that_follows_the_rules_has_no_flags(self):
        self.assertEqual(flags(card(*GOOD)), [])
        self.assertEqual(flags(card("done: 2027-01-09", section="Done", ticked=True)), [])

    def test_each_broken_rule_is_named(self):
        cases = {
            "missing owner, status, goal, next": card(),
            "missing goal": card("owner: agent", "status: blocked", "next: Wait"),
            "owner must be person, agent or joint": card("owner: Dana", *GOOD[1:]),
            "status must be not-started, in-progress or blocked": card(GOOD[0], "status: doing", *GOOD[2:]),
            "due must be a date like 2027-01-31": card(*GOOD, "due: next week"),
            "next is longer than 200 characters": card(*GOOD[:3], "next: " + "x" * 201),
            "issue must be one id like TP-12": card(*GOOD, "issue: TP-12 In review, waiting on proof"),
            "ticked, but not under Done": card("done: 2027-01-09", ticked=True),
            "under Done, but not ticked": card(*GOOD, section="Done"),
            "ticked with no done date": card(section="Done", ticked=True),
            "done must be a date like 2027-01-31": card("done: 2027-02-30", section="Done", ticked=True),
        }
        for want, text in cases.items():
            self.assertEqual(flags(text), [want], want)

    def test_a_line_it_does_not_understand_is_kept_and_reported(self):
        odd = card(*GOOD, "priority: high", "owner: person", "just a remark")
        found = js("check", odd, None, DAY)["cards"][0]
        self.assertEqual([line["text"] for line in found["other"]], ["- priority: high", "- owner: person", "- just a remark"])
        self.assertEqual(found["fields"]["owner"], "agent")
        self.assertEqual(len(found["flags"]), 3)
        self.assertTrue(all("isn't a field this board knows" in flag["text"] for flag in found["flags"]))

    def test_no_line_of_a_file_goes_missing(self):
        text = ("# Tasks\n> a rule\nloose words before any heading\n\n## Now\nloose words under a heading\n"
                "- [ ] Plain title #a #b-c\n  - owner: person\n  - [x] a small step\n  - [ ] another\n   odd indent\n"
                "between cards\n- [ ] **Bold** trailing words\n## Done\n- [X] Finished\n  - done: 2027-01-02\n")
        result = js("check", text, None, DAY)
        held = len(result["rules"]) + len(result["sections"]) + len(result["stray"])
        held += sum(1 + len(found["fields"]) + len(found["subtasks"]) + len(found["other"]) for found in result["cards"])
        self.assertEqual(held, len([line for line in text.splitlines() if line.strip()]))
        self.assertEqual(result["rules"], ["# Tasks", "> a rule", "loose words before any heading"])
        self.assertEqual(result["sections"], ["Now", "Done"])
        self.assertEqual([found["title"] for found in result["cards"]], ["Plain title", "Bold", "Finished"])
        self.assertEqual(result["cards"][0]["tags"], ["a", "b-c"])
        self.assertEqual([task["text"] for task in result["cards"][0]["subtasks"]], ["a small step", "another"])
        self.assertEqual([line["text"] for line in result["stray"]], ["loose words under a heading", "between cards"])
        self.assertEqual([line["text"] for line in result["cards"][0]["other"]], ["odd indent"])
        self.assertEqual(result["notices"][:2], ["Line 6 belongs to no card: loose words under a heading", "Line 12 belongs to no card: between cards"])

    def test_a_file_saved_on_windows_reads_the_same(self):
        text = card(*GOOD, "due: 2027-01-10")
        self.assertEqual(js("check", text.replace("\n", "\r\n"), None, DAY), js("check", text, None, DAY))

    def test_who_must_act(self):
        cases = {("person", "in-progress"): (True, False), ("joint", "in-progress"): (True, False),
                 ("agent", "not-started"): (False, True), ("agent", "blocked"): (False, False)}
        for (owner, status), want in cases.items():
            found = js("check", card(f"owner: {owner}", f"status: {status}", *GOOD[2:]), None, DAY)["cards"][0]
            self.assertEqual((found["needsPerson"], found["agentCanRun"]), want, owner)
        done = js("check", card("owner: agent", "done: 2027-01-09", section="Done", ticked=True), None, DAY)["cards"][0]
        self.assertEqual((done["needsPerson"], done["agentCanRun"]), (False, False))


class TheTracker(NeedsNode):
    def test_it_flags_a_disagreement_and_never_settles_it(self):
        cases = {
            ("TP-1", False): [],
            ("TP-2", False): ["the tracker says Done, and this is still open"],
            ("tp-2", False): ["the tracker says Done, and this is still open"],
            ("TP-9", False): ["TP-9 isn't in the tracker file"],
            ("TP-1", True): ["ticked here, and the tracker still says In progress"],
            ("TP-2", True): [],
        }
        for (issue, ticked), want in cases.items():
            lines = ("done: 2027-01-09", f"issue: {issue}") if ticked else (*GOOD, f"issue: {issue}")
            text = card(*lines, section="Done" if ticked else "Now", ticked=ticked)
            result = js("check", text, TRACKER, DAY)
            self.assertEqual([flag["text"] for flag in result["cards"][0]["flags"]], want, issue)
            self.assertEqual(result["cards"][0]["ticked"], ticked)
            self.assertEqual(result["mismatches"], len(want))

    def test_a_closed_state_is_matched_whatever_its_capitals(self):
        tracker = dict(TRACKER, issues={"TP-2": "done"})
        self.assertEqual(flags(card(*GOOD, "issue: TP-2"), tracker), ["the tracker says done, and this is still open"])

    def test_it_says_when_there_was_nothing_to_compare_with(self):
        text = card(*GOOD, "issue: TP-2")
        for nothing in (None, {}, {"issues": None}, [], "TP-2"):
            result = js("check", text, nothing, DAY)
            self.assertEqual(result["notices"], ["No tracker file was given, so nothing was compared with it."])
            self.assertEqual(result["mismatches"], 0)

    def test_it_says_when_the_tracker_file_is_old(self):
        self.assertEqual(js("check", card(*GOOD), dict(TRACKER, exported="2027-01-13"), DAY)["notices"], [])
        self.assertEqual(js("check", card(*GOOD), dict(TRACKER, exported="2027-01-12"), DAY)["notices"], ["The tracker file is 3 days old."])
        self.assertEqual(js("check", card(*GOOD), dict(TRACKER, exported="soon"), DAY)["notices"], ["The tracker file doesn't say when it was exported."])

    def test_two_open_cards_on_one_issue(self):
        text = card(*GOOD, "issue: TP-1") + "- [ ] **Second**\n" + "".join(f"  - {line}\n" for line in (*GOOD, "issue: TP-1"))
        self.assertEqual(flags(text, TRACKER), ['shares issue TP-1 with "A card"'])


class TheDates(NeedsNode):
    def test_late_and_soon(self):
        cases = {"2027-01-14": ["overdue by 1 day"], "2027-01-05": ["overdue by 10 days"], "2027-01-15": ["due today"],
                 "2027-01-16": ["due tomorrow"], "2027-01-17": []}
        for due, want in cases.items():
            self.assertEqual(flags(card(*GOOD, f"due: {due}")), want, due)

    def test_a_finished_card_is_never_late(self):
        self.assertEqual(flags(card("done: 2027-01-09", "due: 2027-01-01", section="Done", ticked=True)), [])

    def test_the_day_has_to_be_a_day(self):
        with self.assertRaises(AssertionError):
            js("check", card(*GOOD), None, "today")


class ThePrompt(NeedsNode):
    def test_it_carries_the_card_and_the_stop_rule(self):
        agent, joint = (js("prompt", card(f"owner: {owner}", *GOOD[1:], "issue: TP-1"))[0] for owner in ("agent", "joint"))
        for text in (agent, joint):
            self.assertIn("A card", text)
            self.assertIn("Goal: Something is better", text)
            self.assertIn("Next step: Do the next thing", text)
            self.assertIn("Tracker issue: TP-1", text)
            self.assertIn("Stop and ask before anything that can't be undone.", text)
            self.assertIn("tick it only with proof that it works", text)
        self.assertIn("A person must approve the result.", joint)
        self.assertNotIn("A person must approve the result.", agent)


class ThePage(unittest.TestCase):
    """These read the files as text, so they run with or without Node."""
    NETWORK = ("fetch(", "XMLHttpRequest", "WebSocket", "EventSource", "sendBeacon", "importScripts", "import(", "innerHTML",
               "outerHTML", "insertAdjacentHTML", "document.write", "eval(", "Function(", "localStorage", "sessionStorage", "cookie",
               ".src", "Image(", "postMessage", "window.open", "location")

    def test_the_browser_is_told_to_refuse_every_connection(self):
        page = (HERE / "index.html").read_text(encoding="utf-8")
        rule = re.search(r'<meta http-equiv="Content-Security-Policy" content="([^"]+)">', page)[1]
        parts = dict(part.strip().split(" ", 1) for part in rule.split(";"))
        self.assertEqual(parts, {"default-src": "'none'", "script-src": "'self'", "style-src": "'self'", "img-src": "'self'",
                                 "base-uri": "'none'", "form-action": "'none'"})
        self.assertLess(page.index("Content-Security-Policy"), page.index("<script"))
        self.assertLess(page.index("Content-Security-Policy"), page.index("<link"))

    def test_the_page_loads_only_its_own_files(self):
        page = (HERE / "index.html").read_text(encoding="utf-8")
        loaded = re.findall(r'<(?:script|link|img|iframe|object|embed|source|video|audio)\b[^>]*?(?:src|href)="([^"]+)"', page)
        self.assertEqual(sorted(loaded), ["board.css", "board.js", "page.js", "sample.js"])
        for name in loaded:
            self.assertTrue((HERE / name).is_file(), name)
        self.assertEqual(re.findall(r"<script(?![^>]*\bsrc=)", page), [])
        self.assertNotIn("<form", page)
        self.assertNotRegex(page, r'\son\w+="')
        self.assertNotIn("url(", (HERE / "board.css").read_text(encoding="utf-8"))
        self.assertNotIn("@import", (HERE / "board.css").read_text(encoding="utf-8"))

    def test_the_scripts_have_no_way_to_send_or_save(self):
        for name in ("board.js", "page.js"):
            text = (HERE / name).read_text(encoding="utf-8")
            for word in self.NETWORK:
                self.assertNotIn(word, text, f"{name}: {word}")
        self.assertNotIn("require(", (HERE / "board.js").read_text(encoding="utf-8"))
        self.assertNotIn("require(", (HERE / "page.js").read_text(encoding="utf-8"))

    def test_the_command_line_check_opens_files_and_nothing_else(self):
        text = (HERE / "check.js").read_text(encoding="utf-8")
        self.assertEqual(re.findall(r'require\("([^"]+)"\)', text), ["fs", "path", "./board.js"])
        self.assertEqual(len(re.findall(r"\brequire\b", text)), 3)
        self.assertEqual(re.findall(r"fs\.(\w+)", text), ["readFileSync", "writeFileSync"])
        for word in ("child_process", "http", "net", "fetch(", "eval(", "Function(", "import("):
            self.assertNotIn(word, text.replace("--sample", ""), word)

    def test_a_reader_without_scripts_is_told_what_the_page_does(self):
        page = (HERE / "index.html").read_text(encoding="utf-8")
        plain = re.search(r"<noscript>(.*?)</noscript>", page, re.S)[1]
        self.assertIn("It only reads.", plain)
        self.assertIn("/blob/main/11-shared-board/README.md", plain)


if __name__ == "__main__":
    unittest.main()
