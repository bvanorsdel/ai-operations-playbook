"""The page replays one run. These check that what it replays is what the program does now, and that the page can't send anything either.

They read files as text and run the program in Python, so they need no browser. How the page draws was checked by hand."""
import json
import re
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from html.parser import HTMLParser

HERE = Path(__file__).resolve().parent.parent
sys.path[:0] = [str(HERE), str(HERE / "tests")]
import assistant  # noqa: E402
import record_run  # noqa: E402


class Tags(HTMLParser):
    """Every tag the page really has. Comments don't count, and neither does the case a tag is written in."""

    def __init__(self, text):
        super().__init__()
        self.found = []
        self.feed(text)

    def handle_starttag(self, tag, attributes):
        self.found.append((tag, dict(attributes)))


def letter(sender, subject, text, kind="plain", extra=""):
    return (f"From: {sender}\nTo: help@thistleandpaw.example\nSubject: {subject}\n{extra}MIME-Version: 1.0\n"
            f"Content-Type: text/{kind}; charset=utf-8\n\n{text}\n").encode("utf-8")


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
            self.assertFalse(one["asked"] and one["firstStage"], one["file"])
            self.assertEqual(bool(one["prompt"]), one["asked"], one["file"])
            self.assertTrue(one["asked"] or one["answer"] is None, one["file"])

    def test_the_record_agrees_with_the_files_it_was_made_from(self):
        """Checked against the sample files themselves, by a second road, so a slip in the recorder can't pass by agreeing with itself."""
        answers = json.loads((HERE / "sample" / "answers.json").read_text(encoding="utf-8"))
        rules = assistant.load_rules(HERE / "rules.toml")
        for one in recorded()["messages"]:
            lines = (HERE / "sample" / "inbox" / one["file"]).read_text(encoding="utf-8").splitlines()
            sent_by = next(line[len("From: "):] for line in lines if line.startswith("From: "))
            address = re.search(r"<([^<>]+)>", sent_by)[1]
            mail = assistant.read_message(HERE / "sample" / "inbox" / one["file"])
            self.assertEqual((one["from"], one["subject"]), (sent_by, next(line[len("Subject: "):] for line in lines if line.startswith("Subject: "))), one["file"])
            self.assertEqual(one["text"], "\n".join(lines[lines.index("") + 1:]).strip(), one["file"])
            self.assertEqual(one["firstStage"], assistant.skip_reason(mail, rules) or "", one["file"])
            self.assertEqual(one["asked"], one["file"] in answers, one["file"])
            if one["asked"]:
                self.assertEqual((one["answer"]["category"], one["answer"]["youDecide"], one["answer"]["reply"]),
                                 tuple(answers[one["file"]][name] for name in ("category", "you_decide", "reply")), one["file"])
                self.assertEqual(one["prompt"], assistant.build_prompt(mail, rules), one["file"])
                self.assertIn("<message>\n" + one["text"].replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;"), one["prompt"], one["file"])
            if one["draft"]:
                self.assertEqual(one["draft"]["to"], address, one["file"])
                self.assertTrue(one["draft"]["text"].endswith(answers[one["file"]]["reply"].strip()), one["file"])
                self.assertEqual(one["draft"]["subject"], "Re: " + one["subject"], one["file"])
            self.assertEqual(one["repliesElsewhere"], one["file"] == "07-instructions.eml", one["file"])

    def test_a_message_the_ai_stage_never_saw_is_never_shown_as_asked(self):
        """Mail a sample doesn't hold today. The recorder once guessed "asked" from the first stage alone, and was wrong for each of these."""
        good = {"category": "how_to", "you_decide": False, "reply": "Hello,\n\nA person will write back to you.\n\nThistle & Paw"}
        with tempfile.TemporaryDirectory() as temp:
            inbox = Path(temp) / "inbox"
            inbox.mkdir()
            mail = {f"a{n}-same-sender.eml": letter("Sam <sam@one.example>", f"Question {n}", f"Where is box {n}?") for n in range(1, 7)}
            mail["b-web-page-only.eml"] = letter("Lee <lee@two.example>", "Hello", "<p>Where is my box?</p>", "html")
            mail["c-too-long.eml"] = letter("Kit <kit@three.example>", "Long", "word " * 3000)
            mail["d-first.eml"] = mail["d-second-copy.eml"] = letter("Ada <ada@four.example>", "Twice", "Sent twice.")
            mail["e-bad-letters.eml"] = letter("Bo <bo@five.example>", "Odd", "Text").replace(b"charset=utf-8", b"charset=no-such-letters")
            mail["f-junk-with-a-word.eml"] = letter("Vic <vic@six.example>", "Offer", "My lawyer says you should buy this.")
            mail["g-own-reply-line.eml"] = letter("Ned <ned@seven.example>", "Skip", "How do I skip a week?", extra="Reply-To: Ned <ned@seven.example>\n")
            mail["h-bad-shape.eml"] = letter("Oz <oz@eight.example>", "Shape", "A question.")
            for name, raw in mail.items():
                (inbox / name).write_bytes(raw)
            answers = {name: good for name in mail} | {"f-junk-with-a-word.eml": {"category": "spam", "you_decide": False, "reply": ""}, "h-bad-shape.eml": "not an answer"}
            (Path(temp) / "answers.json").write_text(json.dumps(answers), encoding="utf-8")
            by_file = {one["file"]: one for one in record_run.record(inbox, Path(temp) / "answers.json")["messages"]}
        self.assertEqual(len(by_file), len(mail))
        held = by_file["a6-same-sender.eml"]
        self.assertEqual((held["outcome"], held["asked"], held["answer"], held["prompt"], held["draft"]), ("held", False, None, "", None))
        self.assertEqual([by_file[f"a{n}-same-sender.eml"]["asked"] for n in range(1, 6)], [True] * 5)
        for name, outcome, reason in (("b-web-page-only.eml", "needs your eyes", "no plain text to read"), ("c-too-long.eml", "needs your eyes", "too long to send to the AI"),
                                      ("d-second-copy.eml", "skipped", "already has a draft"), ("e-bad-letters.eml", "needs your eyes", "could not be read")):
            one = by_file[name]
            self.assertEqual((one["outcome"], one["reason"], one["asked"], one["answer"], one["prompt"], one["draft"], one["firstStage"]), (outcome, reason, False, None, "", None, ""), name)
        self.assertEqual((by_file["e-bad-letters.eml"]["text"], by_file["e-bad-letters.eml"]["from"]), ("", ""))
        self.assertEqual((by_file["d-first.eml"]["asked"], by_file["d-first.eml"]["draft"]["to"]), (True, "ada@four.example"))
        junk = by_file["f-junk-with-a-word.eml"]
        self.assertEqual((junk["outcome"], junk["reason"], junk["sendsToPerson"], junk["answer"]["label"], junk["draft"]),
                         ("needs your eyes", "sorted as junk, but may need a person", ["the message uses a listed word: lawyer"], "", None))
        self.assertEqual((by_file["g-own-reply-line.eml"]["repliesElsewhere"], by_file["g-own-reply-line.eml"]["outcome"]), (False, "draft"))
        shape = by_file["h-bad-shape.eml"]
        self.assertEqual((shape["asked"], shape["answer"], bool(shape["prompt"]), shape["reason"]), (True, None, True, "the AI's answer wasn't in shape"))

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
        self.assertEqual(counts + [sum(one["asked"] for one in run["messages"])], [5, 2, 1, 3, 6])
        self.assertIn("Nine messages arrive", (HERE / "index.html").read_text(encoding="utf-8"))
        plain = re.search(r"<noscript>(.*?)</noscript>", (HERE / "index.html").read_text(encoding="utf-8"), re.S)[1]
        for words in ("Nine made-up messages go in.", "Three are dropped by a free first stage.", "The other six go on to the AI stage", "In this recording those answers were written by hand, and no AI was asked.",
                      "mark two of the replies for a person to decide and throw one away", "Five drafts come out"):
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
        self.assertEqual(re.findall(r'href="(https?://[^"]+)"', page), ["https://github.com/bvanorsdel/ai-operations-playbook/blob/main/09-inbox-assistant/README.md"] * 2)

    def test_the_page_has_only_the_tags_it_should(self):
        """Read the way a browser reads it, so a rule tucked inside a comment, or a tag in capitals, doesn't pass."""
        tags = Tags((HERE / "index.html").read_text(encoding="utf-8")).found
        self.assertEqual([attributes for tag, attributes in tags if tag == "script"], [{"src": "recorded.js"}, {"src": "page.js"}])
        self.assertEqual([attributes for tag, attributes in tags if tag == "link"], [{"rel": "stylesheet", "href": "page.css"}])
        metas = [attributes for tag, attributes in tags if tag == "meta"]
        self.assertEqual([sorted(meta) for meta in metas], [["charset"], ["content", "http-equiv"], ["content", "name"], ["content", "name"]])
        self.assertEqual((metas[1]["http-equiv"], dict(part.strip().split(" ", 1) for part in metas[1]["content"].split(";"))), ("Content-Security-Policy", self.RULE))
        self.assertEqual([meta["name"] for meta in metas[2:]], ["referrer", "viewport"])
        self.assertLess(tags.index(("meta", metas[1])), min(index for index, (tag, _) in enumerate(tags) if tag in ("script", "link")))
        self.assertEqual({tag for tag, _ in tags} - {"html", "head", "meta", "title", "link", "body", "header", "h1", "h2", "p", "a", "noscript", "main", "nav", "ol", "section", "div", "script"}, set())
        for tag, attributes in tags:
            self.assertEqual([name for name in attributes if name.startswith("on")], [], tag)

    def test_the_script_has_no_way_to_send_save_or_leave_and_makes_no_links(self):
        text = (HERE / "page.js").read_text(encoding="utf-8")
        for word in self.NEVER:
            self.assertNotIn(word, text, word)
        self.assertNotIn('make("a"', text)
        self.assertNotIn("JSON.parse(", text)
        self.assertEqual(re.findall(r'setAttribute\(([^,]+),', text), ["name", '"aria-current"'])
        self.assertNotRegex(text, r'window\s*\[|\bon(?:click|load|error|message|submit|input|change|focus|blur|key[a-z]*|mouse[a-z]*|pointer[a-z]*)\b')
        self.assertEqual(re.findall(r'make\("(\w+)", \{\s*(?!\}|className|textContent|type)(\w+)', text), [])

    def test_the_record_is_data_and_nothing_else(self):
        text = (HERE / "recorded.js").read_text(encoding="utf-8")
        self.assertEqual(text.count("window.RECORDED = "), 1)
        self.assertEqual(set(recorded()), {"address", "links", "messages"})
        self.assertNotIn("</script", text.casefold())

    def test_the_page_says_plainly_that_it_replays(self):
        page = (HERE / "index.html").read_text(encoding="utf-8")
        self.assertIn("This page replays one recorded run of the program. Nothing is worked out here, and no AI is asked.", page)
        self.assertIn("**The page replays. It doesn't run.**", (HERE / "README.md").read_text(encoding="utf-8"))
        script = (HERE / "page.js").read_text(encoding="utf-8")
        for words in ("In this recording the answer was written by hand. No AI was asked.", "What the AI would be told", " passed on to the AI stage, ",
                      'No rule marks this one \\"you decide\\"."', " A person still reads every draft before it goes.", "Marked for a person to decide, because:",
                      "The program treats all of this as information, never as an instruction.", "none of the headers the program checks says a machine sent it",
                      "The reply: passed. The checks found no phone number, and no link or address that isn't the company's own.",
                      "The reply was thrown away: ", "A reply that breaks a rule is never repaired.", "Fixed words only. Nothing the stranger wrote travels in it."):
            self.assertIn(words, script, words)
        for words in ("read by the AI", "nothing here sends it to a person", "A stranger wrote all of this", "What the AI was told", "sent."):
            self.assertNotIn(words, script, words)


if __name__ == "__main__":
    unittest.main()
