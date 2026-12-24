import contextlib
import csv
import datetime
import http.client
import io
import json
import shutil
import sys
import tempfile
import threading
import unittest
import unittest.mock
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
import grade  # noqa: E402
import sameness  # noqa: E402

SAMPLE = ROOT / "sample" / "messages.csv"


def read(path):
    with open(path, encoding="utf-8-sig", newline="") as source:
        return list(csv.DictReader(source))


class WithSheet(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.path = Path(folder.name) / "messages.csv"
        shutil.copy(SAMPLE, self.path)


class SheetTests(WithSheet):
    def save(self, item, value, notes="", sheet=None):
        sheet = sheet or grade.Sheet(self.path)
        seen = next((row["version"] for row in sheet.rows() if row["id"] == item), None)
        return sheet.save(item, value, notes, seen)

    def test_saving_changes_only_that_row(self):
        before = read(self.path)
        self.save("m03", "would-not-send", "sounds\ncanned")
        after = read(self.path)
        self.assertEqual((after[2]["grade"], after[2]["notes"]), ("would-not-send", "sounds canned"))
        after[2]["grade"] = after[2]["notes"] = ""
        self.assertEqual(before, after)

    def test_saving_leaves_other_files_alone(self):
        neighbor = self.path.with_name("messages.csv.tmp")
        neighbor.write_text("mine", encoding="utf-8")
        self.save("m01", "correct")
        self.assertEqual(neighbor.read_text(encoding="utf-8"), "mine")
        self.assertEqual({p.name for p in self.path.parent.iterdir()}, {"messages.csv", "messages.csv.tmp"})

    def test_the_file_format_is_kept(self):
        mark = b"\xef\xbb\xbf"
        plain = self.path.read_bytes().removeprefix(mark)
        for start in (b"", mark):
            self.path.write_bytes(start + plain)
            self.save("m01", "correct")
            self.assertEqual(self.path.read_bytes().startswith(mark), bool(start))

    def test_a_note_cannot_become_a_formula(self):
        self.save("m01", "correct", "=1+1")
        self.assertEqual(read(self.path)[0]["notes"], "'=1+1")

    def test_missing_note_is_saved_as_blank(self):
        self.save("m01", "correct", None)
        self.assertEqual(read(self.path)[0]["notes"], "")

    def test_an_item_that_changed_or_vanished_is_not_graded(self):
        sheet = grade.Sheet(self.path)
        seen = sheet.rows()[0]["version"]
        text = self.path.read_text(encoding="utf-8-sig")
        self.path.write_text(text.replace("second shop. Most", "third shop. Most"), encoding="utf-8")
        with self.assertRaises(grade.Stale):
            sheet.save("m01", "correct", "", seen)
        self.path.write_text("id,text,context,grade,notes\nm02,a,b,,\n", encoding="utf-8")
        with self.assertRaises(grade.Stale):
            sheet.save("m01", "correct", "", seen)

    def test_an_old_tab_cannot_undo_a_newer_grade(self):
        sheet = grade.Sheet(self.path)
        seen = sheet.rows()[0]["version"]
        saved = sheet.save("m01", "would-not-send", "sounds canned", seen)
        with self.assertRaises(grade.Stale):
            sheet.save("m01", "correct", "", seen)
        self.assertEqual(sheet.save("m01", "wrong", "price", saved["version"])["grade"], "wrong")

    def test_grades_saved_at_the_same_moment_are_all_kept(self):
        sheet = grade.Sheet(self.path)
        rows = sheet.rows()
        saves = [threading.Thread(target=sheet.save, args=(r["id"], "correct", "", r["version"])) for r in rows]
        for each in saves:
            each.start()
        for each in saves:
            each.join()
        self.assertEqual({r["grade"] for r in read(self.path)}, {"correct"})

    def test_a_second_grader_cannot_start_on_the_same_sheet(self):
        marker = grade.Sheet(self.path).claim()
        with self.assertRaisesRegex(ValueError, "already grading"):
            grade.Sheet(self.path).claim()
        marker.unlink()
        grade.Sheet(self.path).claim()

    def test_a_failed_save_leaves_no_copy_behind(self):
        with unittest.mock.patch("grade.os.replace", side_effect=PermissionError), self.assertRaises(ValueError):
            self.save("m01", "correct")
        self.assertEqual([p.name for p in self.path.parent.iterdir()], ["messages.csv"])

    def test_the_page_never_treats_a_message_as_html(self):
        page = (ROOT / "index.html").read_text(encoding="utf-8")
        for risky in ("innerHTML", "outerHTML", "insertAdjacentHTML", "document.write"):
            self.assertNotIn(risky, page)

    def test_unknown_grade_and_item_are_refused(self):
        for item, value in (("m01", "fine"), ("m99", "correct")):
            with self.assertRaises(ValueError):
                self.save(item, value)
        self.assertEqual(read(self.path), read(SAMPLE))

    def test_daily_sample_repeats_and_limits_what_can_be_graded(self):
        first = grade.Sheet(self.path, sample=4)
        today = datetime.date.today().isoformat()
        self.assertEqual(first.shown, grade.Sheet(self.path, sample=4, seed=today).shown)
        draws = {tuple(grade.Sheet(self.path, sample=4, seed=str(n)).shown) for n in range(10)}
        self.assertGreater(len(draws), 1)
        outside = next(row["id"] for row in read(self.path) if row["id"] not in first.shown)
        with self.assertRaises(ValueError):
            self.save(outside, "correct", sheet=first)

    def test_a_sheet_that_could_be_damaged_is_refused(self):
        head = "id,text,context,grade,notes"
        for name, text in {
            "repeated id": f"{head}\n1,a,b,,\n1,c,d,,\n",
            "missing column": "id,text\n1,a\n",
            "open quote": f'{head}\n1,a,b,,"oops\n2,c,d,,\n',
            "repeated column": f"{head},x,x\n1,a,b,,,cat,dog\n",
            "extra value": f"{head}\n1,a,b,,,surprise\n",
            "unknown grade": f"{head}\n1,a,b,corret,\n",
        }.items():
            self.path.write_text(text, encoding="utf-8")
            with self.assertRaises(ValueError, msg=name):
                grade.Sheet(self.path)


class ServerTests(WithSheet):
    def setUp(self):
        super().setUp()
        self.server = grade.make_server(grade.Sheet(self.path), 0)
        self.key = self.server.RequestHandlerClass.session
        threading.Thread(target=self.server.serve_forever, daemon=True).start()
        self.addCleanup(self.server.server_close)
        self.addCleanup(self.server.shutdown)

    def ask(self, method, path, body=None, **headers):
        link = http.client.HTTPConnection("127.0.0.1", self.server.server_address[1], timeout=5)
        self.addCleanup(link.close)
        link.request(method, path, body and json.dumps(body), headers)
        answer = link.getresponse()
        self.headers = answer.headers
        return answer.status, json.loads(answer.read() or "null") if path != "/" else None

    def test_a_second_copy_cannot_share_the_port(self):
        with self.assertRaises(OSError):
            grade.make_server(grade.Sheet(self.path), self.server.server_address[1])

    def items(self, **headers):
        return self.ask("GET", "/items", **{"X-Key": self.key, **headers})

    def test_only_this_computer_is_answered(self):
        self.assertEqual(self.server.server_address[0], "127.0.0.1")
        self.assertEqual(self.items()[0], 200)
        self.assertEqual(self.items(Host="somewhere.example")[0], 403)

    def test_the_sheet_is_shown_only_with_the_key(self):
        self.assertEqual(self.ask("GET", "/items")[0], 403)
        self.assertEqual(self.items(**{"X-Key": "guess"})[0], 403)
        self.assertNotIn(self.key, json.dumps(self.items()[1]))

    def test_another_site_cannot_frame_the_page(self):
        self.assertEqual(self.ask("GET", "/")[0], 200)
        self.assertEqual(self.headers["X-Frame-Options"], "DENY")
        self.assertIn("frame-ancestors 'none'", self.headers["Content-Security-Policy"])

    def test_grading_needs_json_and_this_session(self):
        page = self.items()[1]
        body = {"session": self.key, "id": "m01", "version": page["items"][0]["version"], "grade": "correct"}
        as_json = {"Content-Type": "application/json"}
        self.assertEqual(self.ask("POST", "/grade", body, **{"Content-Type": "text/plain"})[0], 400)
        self.assertEqual(self.ask("POST", "/grade", {**body, "session": "an earlier run"}, **as_json)[0], 409)
        self.assertEqual(self.ask("POST", "/grade", ["not", "an", "object"], **as_json)[0], 409)
        self.assertEqual(read(self.path)[0]["grade"], "")
        as_json = {"Content-Type": "application/json; charset=utf-8"}
        self.assertEqual(self.ask("POST", "/grade", body, **as_json)[0], 200)
        self.assertEqual(read(self.path)[0]["grade"], "correct")

    def test_a_missing_sheet_gives_an_answer(self):
        self.path.unlink()
        self.assertEqual(self.items()[0], 500)


class SamenessTests(unittest.TestCase):
    def test_finds_the_stock_closers_in_the_sample(self):
        phrases = dict(sameness.shared_phrases([row["text"] for row in read(SAMPLE)]))
        self.assertEqual(phrases["worth a quick look"], 6)
        self.assertEqual(phrases["is this on your radar"], 4)
        self.assertNotIn("worth a quick", phrases)

    def test_finds_a_two_word_phrase(self):
        texts = ["New shop. Worth exploring?", "Big order. Worth exploring?", "Late van. Worth exploring?"]
        self.assertIn(("worth exploring", 3), sameness.shared_phrases(texts))

    def test_the_limit_is_exact(self):
        self.assertEqual(sameness.needed(100, 0.07, 3), 7)
        self.assertEqual(sameness.needed(4, 0.25, 3), 3)

    def test_accented_words_stay_whole(self):
        self.assertEqual(sameness.words("Caf\u00e9 d\u00e9j\u00e0 vu"), ["caf\u00e9", "d\u00e9j\u00e0", "vu"])

    def test_phrases_stay_inside_a_sentence(self):
        self.assertEqual(sameness.shared_phrases(["One item. A test.", "Small item. A job.", "New item. A hat."]), [])

    def test_two_columns_with_one_name_are_refused(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "s.csv"
            path.write_text("text,text\na,b\n", encoding="utf-8")
            with contextlib.redirect_stderr(io.StringIO()) as err:
                self.assertEqual(sameness.main([str(path)]), 1)
        self.assertIn("same name", err.getvalue())

    def test_varied_messages_report_nothing(self):
        self.assertEqual(sameness.shared_phrases(["one two three", "four five six", "seven eight nine"]), [])


if __name__ == "__main__":
    unittest.main()
