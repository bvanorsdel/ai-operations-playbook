"""Draws the scanned balance sheet the second exercise uses, from the list of what is printed on it.

    python build_scan.py           draws documents/2-balance-sheet-2025-scan.png (needs Chrome or Edge on this computer)
    python build_scan.py --check   says whether the picture is out of date. Needs no browser, and the tests run it

The picture is a made-up page. What it says is kept in scan-source/balance-sheet-as-printed.csv, so that
the tests can add the page up and the answers in the leader's notes can't drift away from the picture.
"""
import csv
import hashlib
import html
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
PRINTED = HERE / "scan-source" / "balance-sheet-as-printed.csv"
PICTURE = HERE / "documents" / "2-balance-sheet-2025-scan.png"
MARK = HERE / "scan-source" / "scan-built-from.txt"
HEADINGS = ("Assets", "Liabilities")
STYLE = """
html { background: #6f6f6f; }
body { margin: 0; width: 1000px; height: 1300px; overflow: hidden; }
.sheet { position: absolute; left: 46px; top: 34px; width: 900px; height: 1220px; background: #f3f1ea; transform: rotate(-0.8deg);
  box-shadow: 0 0 14px #333; font: 25px/1.5 "Courier New", Courier, monospace; color: #262626; filter: blur(0.35px) contrast(1.15); }
.sheet::after { content: ""; position: absolute; inset: 0; background:
  radial-gradient(circle at 12% 18%, rgba(0,0,0,.10) 0 2px, transparent 3px), radial-gradient(circle at 71% 9%, rgba(0,0,0,.08) 0 1px, transparent 2px),
  radial-gradient(circle at 83% 64%, rgba(0,0,0,.10) 0 2px, transparent 3px), radial-gradient(circle at 33% 88%, rgba(0,0,0,.08) 0 2px, transparent 3px),
  linear-gradient(90deg, rgba(0,0,0,.07), transparent 6%, transparent 93%, rgba(0,0,0,.09)); }
.inner { padding: 90px 80px; }
h1 { font-size: 30px; margin: 0; }
p { margin: 0; }
table { border-collapse: collapse; width: 100%; margin-top: 44px; }
td { padding: 3px 0; }
td.amount { text-align: right; }
tr.heading td { padding-top: 26px; font-weight: bold; text-decoration: underline; }
tr.total td { border-top: 2px solid #262626; font-weight: bold; }
"""


def printed():
    """The page's heading lines, then its rows as (name, amount), where a heading has no amount."""
    rows = [row for row in csv.reader(PRINTED.read_text(encoding="utf-8").splitlines()) if any(cell.strip() for cell in row)]
    cut = next(index for index, row in enumerate(rows) if row[0] == "Line")
    return [row[0] for row in rows[:cut]], [(row[0], row[1].strip()) for row in rows[cut + 1:]]


def page():
    heading, rows = printed()
    lines = []
    for name, amount in rows:
        kind = "heading" if name in HEADINGS else "total" if name.startswith("Total") else ""
        shown = f"{int(amount):,}" if amount else ""
        lines.append(f'<tr class="{kind}"><td>{html.escape(name)}</td><td class="amount">{shown}</td></tr>')
    top = f"<h1>{html.escape(heading[0])}</h1>" + "".join(f"<p>{html.escape(line)}</p>" for line in heading[1:])
    return ('<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"><style>' + STYLE + '</style></head><body><div class="sheet">'
            '<div class="inner">' + top + "<table>" + "".join(lines) + "</table></div></div></body></html>")


def draw(out):
    """Has a browser on this computer take a picture of the page. It opens one local file and reaches nothing else."""
    names = ("chrome", "google-chrome", "chromium", "msedge")
    places = (r"C:\Program Files\Google\Chrome\Application\chrome.exe", r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
              "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome")
    browser = next((found for found in map(shutil.which, names) if found), None) or next((place for place in places if Path(place).is_file()), None)
    if not browser:
        sys.exit("No Chrome or Edge was found to draw the picture with.")
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as work:
        source = Path(work) / "page.html"
        source.write_text(page(), encoding="utf-8")
        subprocess.run([browser, "--headless=new", "--disable-gpu", f"--user-data-dir={Path(work) / 'profile'}", "--hide-scrollbars",
                        "--force-device-scale-factor=1", "--window-size=1000,1300", f"--screenshot={out}", source.as_uri()],
                       check=True, capture_output=True, timeout=120)


def mark_of(picture):
    """What the picture was drawn from, and the picture's own fingerprint. The check can't read the picture.
    It can tell that the page has changed since the drawing, and that the file is the one that was drawn."""
    return ("2-balance-sheet-2025-scan.png was drawn from the page whose fingerprint is:\n" + hashlib.sha256(page().encode("utf-8")).hexdigest()
            + "\nThe fingerprint of the picture itself is:\n" + hashlib.sha256(picture).hexdigest() + "\n")


if __name__ == "__main__":
    if sys.argv[1:] not in ([], ["--check"]):
        sys.exit("Use: python build_scan.py [--check]")
    if sys.argv[1:] == ["--check"]:
        drawn = PICTURE.read_bytes() if PICTURE.is_file() else b""
        kept = MARK.read_text(encoding="utf-8").replace("\r\n", "\n") if MARK.is_file() else ""
        sys.exit(0 if drawn and kept == mark_of(drawn) else "Out of date: the scanned balance sheet. Run: python build_scan.py")
    draw(PICTURE)
    MARK.write_text(mark_of(PICTURE.read_bytes()), encoding="utf-8", newline="\n")
    print(f"Drew {PICTURE.name}")
