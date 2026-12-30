"""The worksheet is only worth using if it never loses a line, never invents a step, and only says what it can see.

examples.js is the two example files in a form the page can load. After changing an example, rebuild it:

    python tests/test_worksheet.py --write
"""
import json
import os
import re
import shutil
import subprocess
import sys
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent.parent
NODE = shutil.which("node")
EXAMPLES = {"sales": "sales-research.md", "intake": "document-intake.md"}


def example(key):
    return (HERE / "examples" / EXAMPLES[key]).read_text(encoding="utf-8").replace("\r\n", "\n")


def built():
    return "window.EXAMPLES = " + json.dumps({key: example(key) for key in EXAMPLES}, ensure_ascii=False, indent=1) + ";\n"


def js(fn, *args):
    done = subprocess.run([NODE, "tests/harness.js"], cwd=HERE, input=json.dumps({"fn": fn, "args": args}),
                          capture_output=True, text=True, encoding="utf-8", timeout=60)
    if done.returncode:
        raise AssertionError(done.stderr)
    return json.loads(done.stdout)


def sheet(*steps, title="A process", purpose=""):
    """A worksheet as text. Each step is (what, who, check, stop)."""
    lines = [f"# {title}", ""] + ([f"for: {purpose}", ""] if purpose else [])
    for number, (what, who, check, stop) in enumerate(steps, 1):
        lines += [f"## {number}. {what}".rstrip(), f"- done by: {who}".rstrip(), f"- checked by: {check}".rstrip(), f"- stops when: {stop}".rstrip(), ""]
    return "\n".join(lines)


PERSON = ("Decide", "person", "", "")
AI = ("Write the draft", "ai", "A person reads it", "After one draft")


class NeedsNode(unittest.TestCase):
    def setUp(self):
        if NODE:
            return
        if os.environ.get("CI"):
            self.fail("Node is needed to test the worksheet, and it wasn't found.")
        self.skipTest("Node isn't installed, so the worksheet's own logic wasn't tested.")


class TheExamples(NeedsNode):
    def test_the_page_shows_the_same_examples_the_folder_holds(self):
        self.assertEqual((HERE / "examples.js").read_text(encoding="utf-8").replace("\r\n", "\n"), built(),
                         "examples.js is out of date. Run: python tests/test_worksheet.py --write")

    def test_every_line_of_each_example_is_read(self):
        for key in EXAMPLES:
            read = js("read", example(key))
            self.assertEqual(read["sheet"]["stray"], [], key)
            self.assertTrue(read["sheet"]["title"] and read["sheet"]["purpose"] and read["sheet"]["notes"], key)
            self.assertEqual(read["counts"]["unsaid"], 0, key)

    def test_an_example_is_written_back_exactly_as_it_is_kept(self):
        for key in EXAMPLES:
            self.assertEqual(js("read", example(key))["text"], example(key), key)

    def test_the_write_up_quotes_what_the_page_says_about_each_example(self):
        page = (HERE / "README.md").read_text(encoding="utf-8")
        for key in EXAMPLES:
            read = js("read", example(key))
            self.assertIn(read["summary"], page, key)
            for note in read["notes"]:
                self.assertIn(note, page, key)
        self.assertEqual(len(js("read", example("sales"))["notes"]), 2)
        self.assertEqual(js("read", example("intake"))["notes"], [])

    def test_the_sales_example_has_the_steps_its_own_page_has(self):
        """One process, start to finish is the source. Its table has ten steps. Here its seventh is two lines, and sending the message has a line of its own."""
        source = (HERE.parent / "13-process-to-product" / "README.md").read_text(encoding="utf-8")
        self.assertEqual(len(re.findall(r"^\| \d+\. ", source, re.M)), 10)
        self.assertEqual(js("read", example("sales"))["counts"]["steps"], 12)
        for phrase in ("do-not-research list", "40 words at most", "labeled unconfirmed", "It never sends one"):
            self.assertIn(phrase, source)


class TheText(NeedsNode):
    def test_a_filled_in_worksheet_reads_back_the_same(self):
        text = sheet(PERSON, AI, ("Check the total", "rule", "", "The total is wrong"), purpose="Nobody waits")
        read = js("read", text)
        self.assertEqual(read["text"], text)
        self.assertEqual([step["by"] for step in read["sheet"]["steps"]], ["person", "ai", "rule"])
        self.assertEqual(read["sheet"]["purpose"], "Nobody waits")

    def test_a_line_it_does_not_understand_is_kept_and_reported(self):
        text = sheet(PERSON) + "- priority: high\nA loose remark\n"
        stray = js("read", text)["sheet"]["stray"]
        self.assertEqual([(line["line"], line["text"]) for line in stray], [(7, "- priority: high"), (8, "A loose remark")])

    def test_every_line_is_held_somewhere(self):
        text = "\n".join(["# One", "# Two", "for: a", "for: b", "> note", "- done by: person", "## 1. Step", "- done by: person",
                          "- done by: ai", "- done by: a robot", "> late note", "### deeper", "## 2. Next", "- stops when: never"])
        read = js("read", text)["sheet"]
        held = 1 + 1 + len(read["notes"]) + len(read["steps"]) + 2 + len(read["stray"])
        self.assertEqual(held, len(text.split("\n")))
        self.assertEqual([line["line"] for line in read["stray"]], [2, 4, 6, 9, 10, 11, 12])
        self.assertEqual(read["steps"][0]["by"], "person")

    def test_a_word_every_object_knows_is_not_taken_for_a_line_or_a_person(self):
        text = sheet(PERSON) + "- constructor: lost\n- __proto__: lost\n- toString: lost\n"
        self.assertEqual(len(js("read", text)["sheet"]["stray"]), 3)
        for word in ("constructor", "__proto__", "toString", "hasOwnProperty"):
            read = js("read", sheet(("Step", word, "", "")))
            self.assertEqual(read["sheet"]["steps"][0]["by"], "", word)
            self.assertEqual(len(read["sheet"]["stray"]), 1, word)

    def test_a_wrong_answer_does_not_block_the_right_one_after_it(self):
        read = js("read", sheet(PERSON).replace("- done by: person", "- done by: the robot\n- done by: ai"))
        self.assertEqual(read["sheet"]["steps"][0]["by"], "ai")
        self.assertEqual(len(read["sheet"]["stray"]), 1)

    def test_a_step_that_starts_with_a_figure_keeps_it(self):
        read = js("read", "# P\n\n## 3.5 hours of review\n## 10.30 standup call\n## 2.0 release\n## 4. Real step\n")
        self.assertEqual([step["what"] for step in read["sheet"]["steps"]], ["3.5 hours of review", "10.30 standup call", "2.0 release", "Real step"])

    def test_who_does_it_is_one_of_three_and_is_never_guessed(self):
        said = {"person": "person", "A person": "person", "rule": "rule", "a fixed rule": "rule", "code": "rule", "AI": "ai", "an ai": "ai"}
        for typed, means in said.items():
            self.assertEqual(js("read", sheet(("Step", typed, "", "")))["sheet"]["steps"][0]["by"], means, typed)
        read = js("read", sheet(("Step", "the intern, mostly", "", "")))
        self.assertEqual(read["sheet"]["steps"][0]["by"], "")
        self.assertEqual(len(read["sheet"]["stray"]), 1)
        self.assertIn("Step 1 doesn't say who does it.", read["notes"])

    def test_the_numbers_in_the_text_do_not_matter(self):
        read = js("read", "# P\n\n## 7) First\n- done by: person\n\n##Second\n- done by: person\n\n## 3. 2026 plan\n- done by: person\n")
        self.assertEqual([step["what"] for step in read["sheet"]["steps"]], ["First", "Second", "2026 plan"])
        self.assertIn("## 1. First", read["text"])
        self.assertIn("## 3. 2026 plan", read["text"])

    def test_a_file_saved_on_windows_or_with_a_mark_in_front_reads_the_same(self):
        text = sheet(PERSON, AI)
        plain = js("read", text)["sheet"]
        self.assertEqual(js("read", "\ufeff" + text.replace("\n", "\r\n"))["sheet"], plain)
        self.assertEqual(plain["title"], "A process")

    def test_what_is_typed_in_one_box_cannot_become_another_step(self):
        forged = {"title": "T\n## 9. Forged", "purpose": "p\n> forged note", "notes": ["n\n## 8. Forged"],
                  "steps": [{"what": "Real\n## 2. Forged\n- done by: ai", "by": "person", "check": "c\n- stops when: forged", "stop": "s\n# Forged"}]}
        read = js("read", js("write", forged))
        self.assertEqual(len(read["sheet"]["steps"]), 1)
        self.assertEqual(read["sheet"]["steps"][0]["by"], "person")
        self.assertEqual(read["sheet"]["steps"][0]["stop"], "s # Forged")
        self.assertEqual(read["sheet"]["notes"], ["n ## 8. Forged"])
        self.assertEqual(read["sheet"]["stray"], [])

    def test_a_who_the_page_does_not_know_is_written_as_blank(self):
        self.assertIn("- done by:\n", js("write", {"title": "T", "steps": [{"what": "Step", "by": "robot", "check": "", "stop": ""}]}))

    def test_it_stops_at_a_hundred_steps_and_says_so(self):
        text = "# Long\n\n" + "".join(f"## {n}. Step\n- done by: person\n" for n in range(1, 103))
        read = js("read", text)["sheet"]
        self.assertEqual(len(read["steps"]), 100)
        self.assertEqual(len(read["stray"]), 4)

    def test_a_very_long_line_is_read_quickly(self):
        long = "a" + " " * 200000 + "b"
        read = js("read", f"# T\n\n## 1. {long}\n- done by: person\n{long}\n- {long}: x\n")
        self.assertEqual(read["sheet"]["steps"][0]["what"], "a b")
        self.assertEqual(len(read["sheet"]["stray"]), 2)


class TheNotes(NeedsNode):
    def notes(self, *steps):
        return js("read", sheet(*steps))["notes"]

    def test_a_filled_in_worksheet_has_none(self):
        self.assertEqual(self.notes(AI, PERSON), [])

    def test_an_ai_step_needs_a_check_and_a_stop(self):
        self.assertEqual(self.notes(("Write", "ai", "", ""), PERSON),
                         ["Step 1 is done by an AI, and nothing is named that checks it.", "Step 1 is done by an AI, and it doesn't say when the AI stops."])

    def test_a_word_that_says_nothing_counts_as_blank(self):
        for word in ("none", "Nothing.", "n/a", "-", "TBD", "nobody"):
            self.assertEqual(len(self.notes(("Write", "ai", word, word), PERSON)), 2, word)

    def test_a_person_or_a_rule_may_leave_them_blank(self):
        self.assertEqual(self.notes(("Check", "rule", "", "The total is wrong"), PERSON), [])

    def test_an_ai_in_the_last_step_has_nothing_after_it(self):
        self.assertEqual(self.notes(PERSON, AI), ["Step 2 is the last step and an AI does it, so no later step looks at what it produces."])

    def test_no_person_anywhere(self):
        self.assertIn("No step is done by a person. If that's what you want, say so in a note.", self.notes(AI, ("Check", "rule", "", "x")))

    def test_the_two_whole_worksheet_points_wait_until_every_step_has_an_answer(self):
        self.assertEqual(self.notes(("Check", "rule", "", ""), ("Later", "", "", "")), ["Step 2 doesn't say who does it."])

    def test_a_step_with_nothing_in_it_is_said_once(self):
        self.assertEqual(self.notes(("", "", "", ""), ("", "", "none", "-")), ["Step 1 is empty.", "Step 2 is empty."])

    def test_no_stop_anywhere(self):
        self.assertEqual(self.notes(PERSON, ("Check", "rule", "", "")), ["No step says when to stop."])

    def test_a_step_with_no_description_and_a_worksheet_with_no_steps(self):
        self.assertIn("Step 1 doesn't say what happens.", self.notes(("", "person", "", "x")))
        self.assertEqual(len(js("read", "# Empty\n")["notes"]), 1)
        self.assertEqual(js("read", "# Empty\n")["summary"], "No steps yet.")

    def test_the_count_line(self):
        self.assertEqual(js("read", sheet(PERSON))["summary"], "1 step: 1 by a person, 0 by a fixed rule, 0 by an AI.")
        self.assertEqual(js("read", sheet(PERSON, AI, ("Step", "", "", "")))["summary"],
                         "3 steps: 1 by a person, 0 by a fixed rule, 1 by an AI, 1 not said.")

    def test_the_notes_never_judge_a_check_only_whether_one_is_named(self):
        self.assertEqual(self.notes(("Write", "ai", "The same AI reads it again", "When it feels done"), PERSON), [])
        self.assertIn("can't tell whether a check is a good one", (HERE / "README.md").read_text(encoding="utf-8"))


class ThePage(unittest.TestCase):
    """These read the files as text, so they run with or without Node. Nothing here opens a browser:
    how the page draws was checked by hand."""
    # Words the page's scripts must not contain. They are only ever searched for as text. None of them is run.
    NEVER = ("fetch(", "XMLHttpRequest", "WebSocket", "EventSource", "sendBeacon", "importScripts", "import(", "innerHTML",
             "outerHTML", "insertAdjacentHTML", "createContextualFragment", "setHTMLUnsafe", "srcdoc", "document.write", "eval(",
             "Function(", "localStorage", "sessionStorage", "indexedDB", "cookie", "src", "Image(", "postMessage", "open(", "location",
             "href", ".click(", "submit(", "navigate(", "require(", "RTCPeerConnection", "pushState", "replaceState", "window.name")
    SCRIPTS = ("worksheet.js", "examples.js", "page.js")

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
        self.assertEqual(sorted(loaded), ["examples.js", "page.css", "page.js", "worksheet.js"])
        for name in loaded:
            self.assertTrue((HERE / name).is_file(), name)
        self.assertEqual(re.findall(r"<script(?![^>]*\bsrc=)", page), [])
        self.assertNotIn("<form", page)
        self.assertNotIn("<img", page)
        self.assertNotRegex(page, r'\son\w+="')
        self.assertNotIn("url(", (HERE / "page.css").read_text(encoding="utf-8"))
        self.assertNotIn("@import", (HERE / "page.css").read_text(encoding="utf-8"))

    def test_the_scripts_have_no_ordinary_way_to_send_save_or_leave(self):
        for name in self.SCRIPTS:
            text = (HERE / name).read_text(encoding="utf-8")
            for word in self.NEVER:
                self.assertNotIn(word, text, f"{name} contains {word}")

    def test_the_page_decides_nothing_the_tests_cannot_see(self):
        """What counts as blank, and every note, comes from worksheet.js. The page only draws."""
        page = (HERE / "page.js").read_text(encoding="utf-8")
        for call in ("Worksheet.parse(", "Worksheet.write(", "Worksheet.review(", "Worksheet.summary(", "Worksheet.isBlank("):
            self.assertIn(call, page)
        self.assertNotIn("is done by an AI", page)

    def test_no_box_on_the_page_asks_for_spell_checking(self):
        self.assertNotIn("spellcheck: true", (HERE / "page.js").read_text(encoding="utf-8"))
        page = (HERE / "index.html").read_text(encoding="utf-8")
        boxes = re.findall(r"<(?:input|textarea)\b[^>]*>", page)
        self.assertEqual(len(boxes), 4)
        for found in boxes:
            self.assertIn('spellcheck="false"', found)

    def test_text_pasted_in_is_not_written_over_and_the_form_is_not_replaced_unasked(self):
        """These read the script as text. Whether the page behaves was checked by hand."""
        page = (HERE / "page.js").read_text(encoding="utf-8")
        self.assertIn('if (!waiting) el("text").value = Worksheet.write(sheet);', page)
        # A start button asks before it replaces edited work or text waiting in the box. Reading the box in keeps that text.
        self.assertIn("!(edited || (waiting && !keepsText)) || window.confirm(", page)
        self.assertEqual((page.count("mayReplace(false)"), page.count("mayReplace(true)")), (1, 1))
        self.assertIn("window.confirm(", page)

    def test_a_reader_without_scripts_is_told_what_the_page_does(self):
        page = (HERE / "index.html").read_text(encoding="utf-8")
        told = re.search(r"<noscript>(.*?)</noscript>", page, re.S)[1]
        for phrase in ("who does it", "what checks it", "when it stops", "only looks for blanks", "examples/sales-research.md", "README.md"):
            self.assertIn(phrase, told)

    def test_every_link_on_the_page_is_a_file_in_this_folder(self):
        page = (HERE / "index.html").read_text(encoding="utf-8")
        front = "https://github.com/bvanorsdel/ai-operations-playbook/blob/main/15-process-worksheet/"
        links = re.findall(r'<a href="([^"]+)"', page)
        self.assertTrue(links)
        for link in links:
            self.assertTrue(link.startswith(front), link)
            self.assertTrue((HERE / link[len(front):]).is_file(), link)

    def test_the_write_up_owns_up_to_what_no_test_covers(self):
        page = (HERE / "README.md").read_text(encoding="utf-8")
        for phrase in ("No test opens a browser", "It remembers nothing", "It doesn't follow step numbers",
                       "connecting anywhere in the background"):
            self.assertIn(phrase, page)


if __name__ == "__main__":
    if sys.argv[1:] == ["--write"]:
        (HERE / "examples.js").write_text(built(), encoding="utf-8", newline="\n")
        print("Wrote examples.js")
    else:
        unittest.main()
