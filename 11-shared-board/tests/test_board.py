"""The board is only worth trusting if it never hides a line, never ticks a box, and never sends your file anywhere."""
import json
import os
import re
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent.parent
NODE = shutil.which("node")
DAY = "2027-01-15"
TRACKER = {"exported": "2027-01-14", "closed": ["Done", "Canceled"], "issues": {"TP-1": "In progress", "TP-2": "Done"}}


def js(fn, *args, zone=None):
    env = dict(os.environ, TZ=zone) if zone else None
    done = subprocess.run([NODE, "tests/harness.js"], cwd=HERE, input=json.dumps({"fn": fn, "args": args}),
                          capture_output=True, text=True, encoding="utf-8", timeout=60, env=env)
    if done.returncode:
        raise AssertionError(done.stderr)
    return json.loads(done.stdout)


def card(*lines, section="Now", ticked=False, title="A card"):
    """One card under one heading, as the text of a task file."""
    body = "".join(f"  - {line}\n" for line in lines)
    return f"# Tasks\n\n## {section}\n\n- [{'x' if ticked else ' '}] **{title}** #ops\n{body}"


GOOD = ("owner: agent", "status: in-progress", "goal: Something is better", "next: Do the next thing")
DONE = card("done: 2027-01-09", section="Done", ticked=True)


def flags(text, tracker=None, today=DAY):
    result = js("check", text, tracker, today)
    return [flag["text"] for found in result["cards"] for flag in found["flags"]] + [line["text"] for line in result["loose"]]


def command(*words, files=None):
    """Runs check.js in a scratch folder that holds the given files, and returns (status, what it printed, what it complained)."""
    with tempfile.TemporaryDirectory() as temp:
        for name, text in (files or {}).items():
            (Path(temp) / name).write_bytes(text if isinstance(text, bytes) else text.encode("utf-8"))
        done = subprocess.run([NODE, str(HERE / "check.js"), *words], cwd=temp, capture_output=True, text=True, encoding="utf-8", timeout=60)
        return done.returncode, done.stdout, done.stderr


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

    def test_the_sample_has_every_kind_of_flag(self):
        result = js("check", (HERE / "TASKS.md").read_text(encoding="utf-8"), json.loads((HERE / "tracker.json").read_text(encoding="utf-8")), DAY)
        self.assertEqual((result["problems"], result["mismatches"], result["notices"], result["loose"]), (1, 3, [], []))
        self.assertEqual(result["sections"], ["Now", "Agent queue", "Waiting on", "Done"])
        self.assertEqual({flag["kind"] for found in result["cards"] for flag in found["flags"]}, {"problem", "tracker", "late", "soon"})
        self.assertEqual(result["counts"], {"all": 9, "person": 5, "agent": 3, "flag": 7, "done": 2})


class TheFile(NeedsNode):
    def test_a_card_that_follows_the_rules_has_no_flags(self):
        self.assertEqual(flags(card(*GOOD)), [])
        self.assertEqual(flags(DONE), [])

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

    def test_an_issue_id_it_cannot_read_is_not_also_looked_up(self):
        for bad in ("TP-2.", "#2", "TP-2, TP-1"):
            self.assertEqual(flags(card(*GOOD, f"issue: {bad}"), TRACKER), ["issue must be one id like TP-12"], bad)

    def test_a_line_it_does_not_understand_is_kept_and_reported(self):
        odd = card(*GOOD, "priority: high", "owner: person", "just a remark")
        result = js("check", odd, None, DAY)
        found = result["cards"][0]
        self.assertEqual([line["text"] for line in found["other"]], ["- priority: high", "- owner: person", "- just a remark"])
        self.assertEqual(found["fields"]["owner"], "agent")
        self.assertEqual([flag["text"] for flag in found["flags"]], [
            "line 10 isn't a line this board knows: - priority: high",
            "line 11 repeats a line this card already has: - owner: person",
            "line 12 isn't a line this board knows: - just a remark"])
        self.assertEqual(result["problems"], 3)

    def test_every_line_is_held_somewhere(self):
        text = ("# Tasks\n> a rule\n\n## Now\nloose words under a heading\n"
                "- [ ] Plain title #a #b-c\n  - owner: person\n  - [x] a small step\n  - [ ] another\n   odd indent\n"
                "between cards\n- [ ] **Pay** the vet before Friday #caf\u00e9\n## Done ##\n- [X] Finished\n  - done: 2027-01-02\n")
        result = js("check", text, None, DAY)
        held = len(result["rules"]) + len(result["sections"]) + len(result["stray"])
        held += sum(1 + len(found["fields"]) + len(found["subtasks"]) + len(found["other"]) for found in result["cards"])
        self.assertEqual(held, len([line for line in text.splitlines() if line.strip()]))
        self.assertEqual(result["rules"], ["# Tasks", "> a rule"])
        self.assertEqual(result["sections"], ["Now", "Done"])
        self.assertEqual([found["title"] for found in result["cards"]], ["Plain title", "Pay the vet before Friday", "Finished"])
        self.assertEqual(result["cards"][0]["tags"], ["a", "b-c"])
        self.assertEqual(result["cards"][1]["tags"], ["caf\u00e9"])
        self.assertEqual([task["text"] for task in result["cards"][0]["subtasks"]], ["a small step", "another"])
        self.assertEqual([line["text"] for line in result["cards"][0]["other"]], ["odd indent"])
        self.assertEqual([line["text"] for line in result["loose"]], [
            "this line belongs to no card: loose words under a heading", "this line belongs to no card: between cards"])

    def test_a_line_that_belongs_to_no_card_is_a_problem_and_not_a_remark(self):
        """Each of these used to pass as a clean file."""
        good = "".join(f"  - {line}\n" for line in GOOD)
        cases = {
            "a card above the first heading": "# Tasks\n- [ ] **Above**\n## Now\n",
            "words above the first heading": "# Tasks\nplain words\n## Now\n- [ ] **Card**\n" + good,
            "a box with no space in it": "## Now\n- [] **Typo**\n",
            "a box with no dash space": "## Now\n-[ ] **Typo**\n",
            "a star for a dash": "## Now\n* [ ] **Typo**\n",
            "a box with no words": "## Now\n- [ ]\n",
            "a heading one level too deep": "## Now\n### Later\n",
            "a comment": "## Now\n<!-- hidden -->\n",
            "a code fence": "## Now\n```\n",
        }
        for name, text in cases.items():
            result = js("check", text, None, DAY)
            self.assertEqual(len(result["loose"]), 1, name)
            self.assertEqual(result["problems"], 1 + sum(len(found["flags"]) for found in result["cards"]), name)
        above = js("check", "# Tasks\n- [ ] **Above**\n" + good + "## Now\n", None, DAY)
        self.assertEqual((len(above["loose"]), above["problems"], above["cards"]), (5, 5, []))

    def test_a_heading_with_no_space_and_a_file_with_a_mark_in_front_still_read(self):
        text = card(*GOOD)
        self.assertEqual(js("check", "\ufeff" + text.replace("## Now", "##Now").replace("# Tasks\n\n", ""), None, DAY)["sections"], ["Now"])
        self.assertEqual(flags("\ufeff" + text), [])

    def test_a_file_saved_on_windows_reads_the_same(self):
        text = card(*GOOD, "due: 2027-01-10")
        self.assertEqual(js("check", text.replace("\n", "\r\n"), None, DAY), js("check", text, None, DAY))

    def test_who_must_act(self):
        cases = {("person", "in-progress"): (True, False, False), ("joint", "in-progress"): (True, False, True),
                 ("joint", "blocked"): (True, False, False), ("agent", "not-started"): (False, True, True),
                 ("agent", "blocked"): (False, False, False), ("Dana", "in-progress"): (False, False, False)}
        for (owner, status), want in cases.items():
            found = js("check", card(f"owner: {owner}", f"status: {status}", *GOOD[2:]), None, DAY)["cards"][0]
            self.assertEqual((found["needsPerson"], found["agentCanRun"], found["promptable"]), want, f"{owner} {status}")
        done = js("check", card("owner: agent", "done: 2027-01-09", section="Done", ticked=True), None, DAY)["cards"][0]
        self.assertEqual((done["needsPerson"], done["agentCanRun"], done["promptable"]), (False, False, False))

    def test_the_counts_the_page_and_the_command_line_share(self):
        text = card("owner: person", *GOOD[1:]) + "- [ ] **Two**\n" + "".join(f"  - {line}\n" for line in GOOD) + "- [ ] **Three**\n" + DONE.partition("## Done")[1] + DONE.partition("## Done")[2]
        self.assertEqual(js("check", text, None, DAY)["counts"], {"all": 3, "person": 1, "agent": 1, "flag": 1, "done": 1})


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
        tracker = dict(TRACKER, issues={" tp-2 ": "done"})
        self.assertEqual(flags(card(*GOOD, "issue: TP-2"), tracker), ["the tracker says done, and this is still open"])

    def test_it_says_when_there_was_nothing_to_compare_with(self):
        result = js("check", card(*GOOD, "issue: TP-2"), None, DAY)
        self.assertEqual((result["notices"], result["mismatches"]), (["No tracker file was given, so nothing was compared with it."], 0))

    def test_a_tracker_file_in_the_wrong_shape_is_refused_and_not_guessed_at(self):
        issues = "The tracker file needs an \"issues\" part that gives one state for each issue id."
        states = "Every state in the tracker file must be text, such as \"In review\"."
        closed = "The tracker file needs a \"closed\" list of the states that mean finished, such as [\"Done\"]."
        cases = [
            (issues, {}), (issues, []), (issues, 5), (issues, "TP-2"), (issues, {"issues": None}),
            (issues, {"closed": ["Done"], "issues": [{"id": "TP-2", "state": "Done"}]}),
            (states, dict(TRACKER, issues={"TP-2": None})), (states, dict(TRACKER, issues={"TP-2": {"name": "Done"}})),
            (states, dict(TRACKER, issues={"TP-2": {"toString": 1}})), (states, dict(TRACKER, issues={"TP-2": 4})),
            (closed, {"issues": {"TP-2": "Done"}}), (closed, dict(TRACKER, closed="Done")), (closed, dict(TRACKER, closed=[1])),
        ]
        for want, bad in cases:
            self.assertEqual(js("check", card(*GOOD, "issue: TP-2"), bad, DAY), {"error": want}, json.dumps(bad))

    def test_it_says_when_the_tracker_file_is_old_or_undated(self):
        self.assertEqual(js("check", card(*GOOD), dict(TRACKER, exported="2027-01-13"), DAY)["notices"], [])
        self.assertEqual(js("check", card(*GOOD), dict(TRACKER, exported="2027-01-12"), DAY)["notices"], ["The tracker file is 3 days old."])
        self.assertEqual(js("check", card(*GOOD), dict(TRACKER, exported="2027-01-16"), DAY)["notices"], ["The tracker file is dated after the day being shown."])
        for undated in ("soon", None, 20270114):
            self.assertEqual(js("check", card(*GOOD), dict(TRACKER, exported=undated), DAY)["notices"], ["The tracker file doesn't say when it was exported."])

    def test_two_open_cards_on_one_issue(self):
        second = "- [ ] **Second**\n" + "".join(f"  - {line}\n" for line in (*GOOD, "issue: tp-1"))
        self.assertEqual(flags(card(*GOOD, "issue: TP-1") + second, TRACKER), ['shares issue tp-1 with "A card"'])
        finished = "- [x] **Old**\n  - done: 2027-01-09\n  - issue: TP-1\n"
        text = "## Done\n" + finished + card(*GOOD, "issue: TP-1").partition("# Tasks\n\n")[2] + second
        self.assertEqual(flags(text), ['shares issue tp-1 with "A card"'])


class TheDates(NeedsNode):
    def test_late_and_soon(self):
        cases = {"2027-01-14": ["overdue by 1 day"], "2027-01-05": ["overdue by 10 days"], "2027-01-15": ["due today"],
                 "2027-01-16": ["due tomorrow"], "2027-01-17": []}
        for due, want in cases.items():
            self.assertEqual(flags(card(*GOOD, f"due: {due}")), want, due)

    def test_a_finished_card_is_never_late(self):
        self.assertEqual(flags(card("done: 2027-01-09", "due: 2027-01-01", section="Done", ticked=True)), [])

    def test_the_day_has_to_be_a_day(self):
        self.assertEqual(js("check", card(*GOOD), None, "today"), {"error": "The date must look like 2027-01-31."})

    def test_today_is_the_date_on_the_wall_and_not_the_one_in_greenwich(self):
        """Half past six in the evening in Arizona is already tomorrow by the universal clock."""
        evening = "2027-01-16T01:30:00Z"
        self.assertEqual(js("today", evening, zone="America/Phoenix"), "2027-01-15")
        self.assertEqual(js("today", evening, zone="UTC"), "2027-01-16")
        self.assertEqual(js("today", "2027-01-15T12:00:00Z", zone="Pacific/Auckland"), "2027-01-16")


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


class TheCommandLine(NeedsNode):
    def test_status_0_for_a_clean_file(self):
        status, out, _ = command("tasks.md", "tracker.json", "--today", DAY, files={"tasks.md": card(*GOOD, "issue: TP-1") + DONE.partition("# Tasks\n\n")[2], "tracker.json": json.dumps(TRACKER)})
        self.assertEqual((status, out), (0, "2 cards, 1 open. 0 need a person. 1 an agent can run.\n0 to fix in the file, 0 to check against the tracker.\n"))

    def test_status_1_for_something_to_fix_or_check(self):
        status, out, _ = command("tasks.md", "--today", DAY, files={"tasks.md": "## Now\n- [] **Typo**\n" + card("owner: person", *GOOD[1:]).partition("\n\n")[2]})
        self.assertEqual(status, 1)
        self.assertEqual(out.splitlines()[:2], ["1 card, 1 open. 1 needs a person. 0 an agent can run.", "  FIX   line 2: this line belongs to no card: - [] **Typo**"])
        files = {"tasks.md": card(*GOOD, "issue: TP-2"), "tracker.json": json.dumps(TRACKER)}
        self.assertEqual(command("tasks.md", "tracker.json", "--today", DAY, files=files)[0], 1)

    def test_status_2_when_it_could_not_check(self):
        good = {"tasks.md": card(*GOOD), "tracker.json": json.dumps(TRACKER)}
        cases = {
            "no file named": ((), good), "three files": (("tasks.md", "tracker.json", "tasks.md"), good), "a missing file": (("gone.md",), good),
            "an empty file": (("tasks.md",), {"tasks.md": ""}), "a file of plain words": (("tasks.md",), {"tasks.md": "# Notes\n> nothing to do\n"}),
            "a tracker that isn't a tracker": (("tasks.md", "tracker.json"), dict(good, **{"tracker.json": "not json"})),
            "a tracker in the wrong shape": (("tasks.md", "tracker.json"), dict(good, **{"tracker.json": "[]"})),
            "a tracker that says only null": (("tasks.md", "tracker.json"), dict(good, **{"tracker.json": "null"})),
            "a tracker with no closed list": (("tasks.md", "tracker.json"), dict(good, **{"tracker.json": '{"issues":{}}'})),
            "a day that isn't one": (("tasks.md", "--today", "Friday"), good), "a day left off": (("tasks.md", "--today"), good),
            "a word it doesn't know": (("tasks.md", "--quiet"), good), "sample with more": (("--sample", "x.md"), good),
        }
        for name, (words, files) in cases.items():
            status, out, complaint = command(*words, files=files)
            self.assertEqual((status, out), (2, ""), name)
            self.assertTrue(complaint.strip(), name)

    def test_help_is_not_a_file_name(self):
        self.assertEqual(command("--help"), (0, "Use: node check.js TASKS.md [tracker.json] [--today 2027-01-15]\n", ""))

    def test_it_reads_the_kinds_of_text_file_windows_tools_write(self):
        text = card(*GOOD)
        for name, data in {"a mark in front": b"\xef\xbb\xbf" + text.encode("utf-8"), "two bytes a letter": b"\xff\xfe" + text.encode("utf-16-le"),
                           "two bytes, other way round": b"\xfe\xff" + text.encode("utf-16-be")}.items():
            self.assertEqual(command("tasks.md", "--today", DAY, files={"tasks.md": data})[0], 0, name)


class ThePage(unittest.TestCase):
    """These read the files as text, so they run with or without Node. Nothing here opens a browser:
    how the page draws was checked by hand."""
    # Words the page's scripts must not contain. They are only ever searched for as text. None of them is run.
    NEVER = ("fetch(", "XMLHttpRequest", "WebSocket", "EventSource", "sendBeacon", "importScripts", "import(", "innerHTML",
             "outerHTML", "insertAdjacentHTML", "createContextualFragment", "setHTMLUnsafe", "srcdoc", "document.write", "eval(",
             "Function(", "localStorage", "sessionStorage", "indexedDB", "cookie", "src", "Image(", "postMessage", "open(", "location",
             "href", ".click(", "submit(", "navigate(", "require(")

    def test_the_browser_is_told_to_refuse_every_connection(self):
        page = (HERE / "index.html").read_text(encoding="utf-8")
        rule = re.search(r'<meta http-equiv="Content-Security-Policy" content="([^"]+)">', page)[1]
        parts = dict(part.strip().split(" ", 1) for part in rule.split(";"))
        self.assertEqual(parts, {"default-src": "'none'", "script-src": "'self'", "style-src": "'self'", "base-uri": "'none'", "form-action": "'none'"})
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
        self.assertNotIn("<img", page)
        self.assertNotRegex(page, r'\son\w+="')
        self.assertNotIn("url(", (HERE / "board.css").read_text(encoding="utf-8"))
        self.assertNotIn("@import", (HERE / "board.css").read_text(encoding="utf-8"))

    def test_the_scripts_have_no_ordinary_way_to_send_save_or_leave(self):
        for name in ("board.js", "page.js"):
            text = (HERE / name).read_text(encoding="utf-8")
            for word in self.NEVER:
                self.assertNotIn(word, text, f"{name}: {word}")

    def test_the_page_decides_nothing_the_tests_cannot_see(self):
        page = (HERE / "page.js").read_text(encoding="utf-8")
        for word in ("Board.VIEWS", "Board.counts(result.cards)", "card.promptable", "Board.today()", "Board.check(board, tracker, day)"):
            self.assertIn(word, page, word)
        for name in ("page.js", "check.js"):
            text = (HERE / name).read_text(encoding="utf-8")
            self.assertNotRegex(text, r"ticked\s*=[^=]", name)
            self.assertNotIn("needsPerson", text, name)
            self.assertNotIn("agentCanRun", text, name)

    def test_the_command_line_check_opens_files_and_nothing_else(self):
        text = (HERE / "check.js").read_text(encoding="utf-8")
        self.assertEqual(re.findall(r'require\("([^"]+)"\)', text), ["fs", "path", "./board.js"])
        self.assertEqual(len(re.findall(r"\brequire\b", text)), 3)
        self.assertEqual(re.findall(r"fs\.(\w+)", text), ["readFileSync", "writeFileSync"])
        self.assertIn('fs.writeFileSync(here("sample.js"),', text)
        for word in ("child_process", "http", "fetch(", "eval(", "Function(", "import("):
            self.assertNotIn(word, text, word)

    def test_a_reader_without_scripts_is_told_what_the_page_does(self):
        page = (HERE / "index.html").read_text(encoding="utf-8")
        plain = re.search(r"<noscript>(.*?)</noscript>", page, re.S)[1]
        self.assertIn("It only reads.", plain)
        self.assertIn("/blob/main/11-shared-board/README.md", plain)

    def test_the_readme_owns_up_to_what_no_test_covers(self):
        page = (HERE / "README.md").read_text(encoding="utf-8")
        self.assertIn("No test opens a browser", page)
        self.assertIn(f"About {round(len((HERE / 'board.js').read_text(encoding='utf-8').splitlines()), -1)} lines", page)


if __name__ == "__main__":
    unittest.main()
