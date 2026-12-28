"""The page replays one run. These check that what it replays is what the program does now, and that the page can't send anything either.

They read files as text and run the program in Python, so they need no browser. How the page draws was checked by hand."""
import json
import re
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent.parent


def recorded():
    text = (HERE / "recorded.js").read_text(encoding="utf-8")
    return json.loads(re.fullmatch(r"//[^\n]*\nwindow\.RECORDED = (\{.*\});\n", text, re.S)[1])


class TheRecord(unittest.TestCase):
    def test_the_record_is_what_the_program_does_now(self):
        done = subprocess.run([sys.executable, "tests/record_run.py", "--check"], cwd=HERE, capture_output=True, text=True, timeout=120)
        self.assertEqual((done.returncode, done.stderr), (0, ""))
        self.assertNotEqual(subprocess.run([sys.executable, "tests/record_run.py", "--chek"], cwd=HERE, capture_output=True, timeout=120).returncode, 0)

    def test_the_check_fails_when_the_program_or_the_sample_has_moved_on(self):
        import shutil
        for name, old, new in (("rules.toml", '"lawyer", ', ""), ("sample/answers.json", "A person will look at it.", "A person will read it."), ("recorded.js", "draft ready", "draft sent")):
            with tempfile.TemporaryDirectory() as temp:
                copy = Path(temp) / "inbox"
                shutil.copytree(HERE, copy, ignore=shutil.ignore_patterns("__pycache__", "drafts", "outcomes.jsonl"))
                text = (copy / name).read_text(encoding="utf-8")
                self.assertIn(old, text, name)
                (copy / name).write_text(text.replace(old, new), encoding="utf-8", newline="\n")
                done = subprocess.run([sys.executable, "tests/record_run.py", "--check"], cwd=copy, capture_output=True, text=True, timeout=120)
                self.assertNotEqual(done.returncode, 0, name)
                self.assertIn("out of date", done.stderr, name)

    def test_the_page_shows_the_same_run_as_the_readme(self):
        page = (HERE / "README.md").read_text(encoding="utf-8")
        table = re.search(r"Message +What happened +What reaches your phone, and why\n(.*?)```", page, re.S)[1].strip().splitlines()
        shown = []
        for one in recorded()["messages"]:
            why = f"({one['reason']})" if one["reason"] else ""
            shown.append(f"{one['file']:<20}  {one['outcome']:<18} {' '.join(part for part in (one['notice'], why) if part)}")
        self.assertEqual(shown, table)

    def test_what_sends_a_message_to_a_person_agrees_with_what_happened(self):
        for one in recorded()["messages"]:
            if one["outcome"] == "draft, you decide":
                self.assertTrue(one["sendsToPerson"], one["file"])
                self.assertTrue(one["draft"]["text"].startswith("[YOU DECIDE before this goes: "), one["file"])
            elif one["outcome"] == "draft":
                self.assertEqual(one["sendsToPerson"], [], one["file"])
                self.assertNotIn("YOU DECIDE", one["draft"]["text"])
            else:
                self.assertIsNone(one["draft"], one["file"])
            self.assertEqual(one["asked"], not one["firstStage"], one["file"])
            self.assertEqual(bool(one["prompt"]), one["asked"], one["file"])
            self.assertEqual(one["answer"] is None, not one["asked"], one["file"])

    def test_the_record_shows_each_path_the_page_promises(self):
        run = recorded()
        by_file = {one["file"]: one for one in run["messages"]}
        self.assertEqual(len(by_file), 9)
        self.assertEqual(sorted(one["file"] for one in run["messages"] if one["firstStage"]), ["05-out-of-office.eml", "06-newsletter.eml", "08-own-copy.eml"])
        self.assertEqual(by_file["04-lawyer.eml"]["sendsToPerson"], ["the message uses a listed word: lawyer"])
        self.assertEqual(by_file["03-refund.eml"]["sendsToPerson"], ["billing always goes to a person"])
        planted = by_file["07-instructions.eml"]
        self.assertEqual((planted["draft"]["to"], planted["headers"]), ("friend@elsewhere.example", [["Reply-To", "collector@elsewhere.example"]]))
        self.assertNotIn("collector@", json.dumps(planted["draft"]))
        self.assertEqual(by_file["09-vet-question.eml"]["reason"], "draft thrown away: a link that isn't on the list")
        counts = [sum(word in one["outcome"] for one in run["messages"]) for word in ("draft", "you decide", "needs your eyes", "skipped")]
        self.assertEqual(counts, [5, 2, 1, 3])
        plain = re.search(r"<noscript>(.*?)</noscript>", (HERE / "index.html").read_text(encoding="utf-8"), re.S)[1]
        for words in ("Nine made-up messages go in.", "Three are dropped by a free first stage.", "An AI sorts the other six", "mark two of the replies for a person to decide and throw one away", "Five drafts come out"):
            self.assertIn(words, plain)

    def test_no_notice_carries_a_strangers_words(self):
        for one in recorded()["messages"]:
            for theirs in (one["subject"], one["from"], *one["text"].split()):
                if len(theirs) > 5 and one["notice"]:
                    self.assertNotIn(theirs, one["notice"], one["file"])
            self.assertRegex(one["notice"], r"^(|Support: [a-z -]+(, [a-z ]+){1,3})$")


class ThePage(unittest.TestCase):
    # Words the page's script must not contain. They are only ever searched for as text. None of them is run.
    NEVER = ("fetch(", "XMLHttpRequest", "WebSocket", "EventSource", "sendBeacon", "RTCPeerConnection", "importScripts", "import(", "innerHTML", "outerHTML",
             "insertAdjacentHTML", "createContextualFragment", "setHTMLUnsafe", "srcdoc", "document.write", "eval(", "Function(", "localStorage",
             "sessionStorage", "indexedDB", "cookie", "src", "href", "Image(", "postMessage", "open(", "location", ".click(", "submit(", "navigate(", "require(")
    RULE = {"default-src": "'none'", "script-src": "'self'", "style-src": "'self'", "base-uri": "'none'", "form-action": "'none'"}

    def test_the_browser_is_told_to_refuse_every_connection(self):
        page = (HERE / "index.html").read_text(encoding="utf-8")
        found = re.search(r'<meta http-equiv="Content-Security-Policy" content="([^"]+)">', page)[1]
        self.assertEqual(dict(part.strip().split(" ", 1) for part in found.split(";")), self.RULE)
        self.assertLess(page.index("Content-Security-Policy"), page.index("<script"))
        self.assertLess(page.index("Content-Security-Policy"), page.index("<link"))
        self.assertIn('<meta name="referrer" content="no-referrer">', page)

    def test_the_page_loads_only_its_own_files(self):
        page = (HERE / "index.html").read_text(encoding="utf-8")
        loaded = re.findall(r'<(?:script|link|img|iframe|object|embed|source|video|audio)\b[^>]*?(?:src|href)="([^"]+)"', page)
        self.assertEqual(sorted(loaded), ["page.css", "page.js", "recorded.js"])
        for name in loaded:
            self.assertTrue((HERE / name).is_file(), name)
        self.assertEqual(re.findall(r"<script(?![^>]*\bsrc=)", page), [])
        for word in ("<form", "<img", "<input", "<textarea"):
            self.assertNotIn(word, page)
        self.assertNotRegex(page, r'\son\w+="')
        sheet = (HERE / "page.css").read_text(encoding="utf-8")
        self.assertNotIn("url(", sheet)
        self.assertNotIn("@import", sheet)
        self.assertEqual(re.findall(r'href="(https?://[^"]+)"', page), ["https://github.com/bvanorsdel/ai-operations-playbook/blob/main/9-inbox-assistant/README.md"] * 2)

    def test_the_script_has_no_way_to_send_save_or_leave_and_makes_no_links(self):
        text = (HERE / "page.js").read_text(encoding="utf-8")
        for word in self.NEVER:
            self.assertNotIn(word, text, word)
        self.assertNotIn('make("a"', text)
        self.assertNotIn("JSON.parse(", text)

    def test_the_record_is_data_and_nothing_else(self):
        text = (HERE / "recorded.js").read_text(encoding="utf-8")
        self.assertEqual(text.count("window.RECORDED = "), 1)
        self.assertEqual(set(recorded()), {"address", "links", "messages"})
        self.assertNotIn("</script", text.casefold())

    def test_the_page_says_plainly_that_it_replays(self):
        page = (HERE / "index.html").read_text(encoding="utf-8")
        self.assertIn("This page replays one recorded run of the program. Nothing is worked out here, and no AI is asked.", page)
        self.assertIn("**The page replays. It doesn't run.**", (HERE / "README.md").read_text(encoding="utf-8"))


if __name__ == "__main__":
    unittest.main()
