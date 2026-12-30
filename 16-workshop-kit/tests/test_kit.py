"""A workshop with a wrong answer in the leader's notes teaches the wrong thing, so every answer is added up here from the documents."""
import csv
import re
import subprocess
import sys
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent.parent
DOCS = HERE / "documents"
NOTES = (HERE / "leaders-notes.md").read_text(encoding="utf-8")
PAGES = ["README.md", "agenda.md", "leaders-notes.md", "exercises/1-sort-what-came-in.md", "exercises/2-make-it-add-up.md", "exercises/3-build-in-steps.md"]


def table(path):
    """A document's heading lines, and its figures as {line: amount}. A heading inside the table has no amount."""
    rows = [row for row in csv.reader(path.read_text(encoding="utf-8").splitlines()) if any(cell.strip() for cell in row)]
    cut = next(index for index, row in enumerate(rows) if row[1].startswith("Amount"))
    figures = {row[0]: int(row[1]) for row in rows[cut + 1:] if row[1].strip()}
    return [row[0] for row in rows[:cut]], figures


def said(number):
    """A figure the way the pages write it."""
    return f"{number:,}"


class TheIncomeStatement(unittest.TestCase):
    def setUp(self):
        self.heading, self.f = table(DOCS / "1-income-statement-2025.csv")

    def test_it_adds_up(self):
        f = self.f
        self.assertEqual(f["Ingredients"] + f["Packaging"] + f["Kitchen wages"], f["Total cost of goods sold"])
        self.assertEqual(f["Sales"] - f["Total cost of goods sold"], f["Gross profit"])
        expenses = ["Owner's pay", "Office and delivery wages", "Rent", "Delivery and courier", "Marketing", "Vehicle", "Insurance", "Depreciation", "Other"]
        self.assertEqual(sum(f[line] for line in expenses), f["Total operating expenses"])
        self.assertEqual(f["Gross profit"] - f["Total operating expenses"], f["Operating profit"])
        self.assertEqual(f["Operating profit"] - f["Interest on the equipment loan"], f["Profit before tax"])
        self.assertEqual(len(f), 3 + 1 + 2 + len(expenses) + 2 + 2)

    def test_the_notes_give_its_figures(self):
        for line in ("Sales", "Total cost of goods sold", "Gross profit", "Total operating expenses", "Operating profit", "Profit before tax",
                     "Interest on the equipment loan", "Ingredients", "Packaging", "Kitchen wages"):
            self.assertIn(said(self.f[line]), NOTES, line)
        self.assertIn("The nine lines under it", NOTES)
        self.assertIn("Year ended December 31, 2025", self.heading)


class TheScannedBalanceSheet(unittest.TestCase):
    ASSETS = ["Cash", "Accounts receivable", "Inventory", "Kitchen equipment, net", "Delivery van, net"]
    OWED = ["Accounts payable", "Customer deposits", "Equipment loan"]

    def setUp(self):
        self.heading, self.f = table(HERE / "scan-source" / "balance-sheet-as-printed.csv")

    def test_the_page_has_one_fault_and_the_notes_name_it(self):
        f = self.f
        lines, printed = sum(f[line] for line in self.ASSETS), f["Total assets"]
        self.assertNotEqual(lines, printed)
        self.assertEqual(sum(f[line] for line in self.OWED), f["Total liabilities"])
        self.assertEqual(f["Total liabilities"] + f["Owner's equity"], f["Total liabilities and equity"])
        self.assertEqual(lines, f["Total liabilities and equity"])
        self.assertIn(f"The five asset lines add up to {said(lines)}. The page says total assets are {said(printed)}. That's {said(lines - printed)} apart.", NOTES)
        self.assertIn(f"add up to {said(lines)}, and the page gives total assets as {said(printed)}", NOTES)

    def test_the_notes_list_every_figure_as_printed(self):
        self.assertEqual(len(self.f), 12)
        for line, amount in self.f.items():
            self.assertIn(f"| {line} | {said(amount)} |", NOTES, line)
        self.assertIn("There are twelve.", (HERE / "exercises" / "2-make-it-add-up.md").read_text(encoding="utf-8"))

    def test_the_picture_is_the_one_drawn_from_that_list(self):
        picture = (DOCS / "2-balance-sheet-2025-scan.png").read_bytes()
        self.assertEqual(picture[:8], b"\x89PNG\r\n\x1a\n")
        done = subprocess.run([sys.executable, "build_scan.py", "--check"], cwd=HERE, capture_output=True, text=True)
        self.assertEqual(done.returncode, 0, done.stderr)


class TheOwnersBooks(unittest.TestCase):
    def setUp(self):
        self.heading, self.f = table(DOCS / "3-owners-books-jan-nov-2025.csv")

    def test_they_add_up(self):
        f = self.f
        self.assertEqual(f["Meal sales"] + f["Treat box sales"], f["Total money in"])
        out = ["Food cost", "Boxes and labels", "Kitchen staff", "Drivers and office", "Owner draw", "Rent", "Courier", "Ads", "Van", "Insurance", "Loan payments", "Misc"]
        self.assertEqual(sum(f[line] for line in out), f["Total money out"])
        self.assertEqual(f["Total money in"] - f["Total money out"], f["Left over"])
        self.assertEqual(len(f), 3 + len(out) + 2)

    def test_the_notes_give_their_figures_and_the_two_made_up_ones(self):
        f = self.f
        for line in ("Total money in", "Total money out", "Left over"):
            self.assertIn(said(f[line]), NOTES, line)
        grouped = f["Food cost"] + f["Boxes and labels"] + f["Kitchen staff"]
        self.assertIn(f"it gets {said(grouped)}, and a gross profit of {said(f['Total money in'] - grouped)}", NOTES)
        self.assertEqual(f["Total money in"] % 11, 0)
        self.assertIn(f"turns {said(f['Total money in'])} into {said(f['Total money in'] // 11 * 12)}", NOTES)

    def test_they_cover_eleven_months_and_say_so(self):
        self.assertIn("January to November 2025", self.heading)
        self.assertIn("January to November 2025, eleven months", NOTES)


class TheEmail(unittest.TestCase):
    EMAIL = (DOCS / "4-email-from-the-owner.txt").read_text(encoding="utf-8")

    def test_everything_the_notes_call_identifying_is_in_it(self):
        listed = re.findall(r"^\| (?:The [^|,]*?, )([^|]+?) \| ", NOTES, re.M)
        self.assertEqual(listed, ["Thistle & Paw LLC", "Ruth Calder", "418 Alder Row, Unit 6", "555-0142", "4471"])
        for item in listed:
            self.assertIn(item, self.EMAIL)
        self.assertEqual(self.EMAIL.count("Ruth Calder"), 2)
        self.assertRegex(self.EMAIL, r"<\S+@\S+\.example>")

    def test_the_company_is_named_on_all_four(self):
        for name in ("documents/1-income-statement-2025.csv", "documents/3-owners-books-jan-nov-2025.csv", "documents/4-email-from-the-owner.txt",
                     "scan-source/balance-sheet-as-printed.csv"):
            self.assertIn("Thistle & Paw LLC", (HERE / name).read_text(encoding="utf-8"), name)

    def test_every_quote_in_the_notes_is_in_a_document(self):
        answer = NOTES[NOTES.index("**Request 3.**"):NOTES.index("**The key numbers.**")]
        quotes = re.findall(r'"([^"]+)"', answer)
        self.assertGreaterEqual(len(quotes), 10)
        everything = "\n".join(path.read_text(encoding="utf-8") for path in DOCS.glob("*") if path.suffix in (".csv", ".txt"))
        for quote in quotes:
            self.assertIn(quote, everything)

    def test_nothing_in_it_could_be_a_real_address_or_number(self):
        self.assertIn(".example>", self.EMAIL)
        self.assertRegex(self.EMAIL, r"\b555-01\d\d\b")


class TheKit(unittest.TestCase):
    def test_the_hour_adds_up_to_sixty_minutes(self):
        agenda = (HERE / "agenda.md").read_text(encoding="utf-8")
        rows = re.findall(r"^\| (\d):(\d\d) \| (\d+) \|", agenda, re.M)
        self.assertEqual(len(rows), 5)
        clock = 0
        for hour, minute, length in rows:
            self.assertEqual(int(hour) * 60 + int(minute), clock)
            clock += int(length)
        self.assertEqual(clock, 60)

    def test_each_exercise_says_the_minutes_the_agenda_gives_it(self):
        agenda = (HERE / "agenda.md").read_text(encoding="utf-8")
        for number, name in enumerate(("1-sort-what-came-in.md", "2-make-it-add-up.md", "3-build-in-steps.md"), 1):
            minutes = re.search(rf"\| (\d+) \| \*\*Exercise {number}\.\*\*", agenda)[1]
            page = (HERE / "exercises" / name).read_text(encoding="utf-8")
            self.assertIn(f"**{minutes} minutes.", page, name)
            parts = [int(found) for found in re.findall(r"^## .*\((\d+) minutes\)$", page, re.M)]
            self.assertEqual(sum(parts), int(minutes), name)
            self.assertIn(f"({minutes} minutes)", NOTES)

    def test_every_link_between_the_pages_leads_to_a_file(self):
        for name in PAGES:
            page = HERE / name
            for link in re.findall(r"\]\(([^)#]+)(?:#[^)]*)?\)", page.read_text(encoding="utf-8")):
                if link.startswith("https://"):
                    continue
                target = (page.parent / link).resolve()
                self.assertTrue(target.exists(), f"{name}: {link}")

    def test_the_file_names_the_exercises_give_are_the_files(self):
        for name in PAGES[3:]:
            for found in re.findall(r"`([\w-]+\.(?:png|csv|txt))`", (HERE / name).read_text(encoding="utf-8")):
                self.assertTrue((DOCS / found).is_file(), found)

    def test_the_typed_copy_of_the_scan_is_not_in_the_folder_people_are_sent(self):
        self.assertEqual(sorted(path.name for path in DOCS.iterdir()),
                         ["1-income-statement-2025.csv", "2-balance-sheet-2025-scan.png", "3-owners-books-jan-nov-2025.csv", "4-email-from-the-owner.txt"])
        self.assertIn("Don't send a link to this repo", NOTES)

    def test_the_notes_warn_about_every_row_the_owners_books_cannot_fill(self):
        owners = table(DOCS / "3-owners-books-jan-nov-2025.csv")[1]
        self.assertIn("no cost of goods sold, no gross profit, no operating expenses and no operating profit", NOTES)
        self.assertIn(f"{said(owners['Left over'])} isn't operating profit", NOTES)
        self.assertIn(f"{said(owners['Total money out'])} includes food, packaging and kitchen staff", NOTES)

    def test_the_pages_to_hand_out_do_not_hold_the_answers(self):
        handed = "\n".join((HERE / name).read_text(encoding="utf-8") for name in PAGES[3:])
        for answer in ("210,500", "201,500", "9,000", "262,700", "548,900", "eleven", "November", "gross profit line", "scan-source"):
            self.assertNotIn(answer, handed)

    def test_the_write_up_says_where_the_kit_comes_from(self):
        page = (HERE / "README.md").read_text(encoding="utf-8")
        for phrase in ("one person at a time, to three analysts", "I wrote it in December 2026, with new exercises", "isn't the firm's procedure",
                       "the exercises are new", "That result is what the firm told me. I didn't measure it."):
            self.assertIn(phrase, page)

    def test_no_page_says_the_hour_has_been_run_with_a_group(self):
        """The kit is built on one-to-one teaching. Nothing in it reports a result from a group session."""
        for name in PAGES:
            text = (HERE / name).read_text(encoding="utf-8").lower()
            for claim in ("when i ran this", "when i ran it", "groups i've run", "every time i run", "in my workshops", "participants told me"):
                self.assertNotIn(claim, text, name)


if __name__ == "__main__":
    unittest.main()
