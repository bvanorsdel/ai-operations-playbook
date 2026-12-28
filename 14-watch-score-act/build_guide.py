"""Builds everything that is made from the guide. Run it after changing the guide or any working file:

    python build_guide.py           guide.html, starter/All prompts.txt and watch-starter.zip
    python build_guide.py --pdf     the same, and guide.pdf first (needs Chrome or Edge on this computer)
    python build_guide.py --check   changes nothing, and fails if any of them is out of date

It reads a small part of Markdown, the part the guide uses: headings, paragraphs, lists, tables, fenced blocks,
bold, italics, code and links. Everything else is shown as plain text.
"""
import hashlib
import html
import io
import re
import shutil
import subprocess
import sys
import tempfile
import zipfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
# What the starter kit holds, besides the starter folder's own files. Each is copied as it stands.
KIT = ("guide.md", "guide.pdf", "watch.js", "run.js", "index.html", "page.js", "page.css")
STAMP = (2027, 1, 1, 0, 0, 0)  # one fixed date for every file in the zip, so it only changes when its contents do
HEAD = """<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<!-- This page runs no scripts at all. The browser is told to refuse them. -->
<meta http-equiv="Content-Security-Policy" content="default-src 'none'; style-src 'self'; base-uri 'none'; form-action 'none'">
<meta name="referrer" content="no-referrer">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Build your own: watch, score, act</title>
<link rel="stylesheet" href="guide.css">
</head>
<body>
<p class="print">This page prints well. There is also <a href="https://bvanorsdel.github.io/ai-operations-playbook/14-watch-score-act/guide.pdf">a PDF</a>, and the same words are in <a href="https://github.com/bvanorsdel/ai-operations-playbook/blob/main/14-watch-score-act/guide.md">guide.md</a>, which is the easier form for an AI assistant to read.</p>
"""


def inline(text):
    """Bold, italics, code and links inside one line. The text is escaped first, so nothing in the guide can become markup."""
    out = html.escape(text, quote=True)
    out = re.sub(r"`([^`]+)`", r"<code>\1</code>", out)
    out = re.sub(r"\[([^\]]+)\]\((https://[^)\s]+)\)", r'<a href="\2">\1</a>', out)
    out = re.sub(r"\*\*([^*]+)\*\*", r"<strong>\1</strong>", out)
    return re.sub(r"(?<![\w*])\*([^*]+)\*(?![\w*])", r"<em>\1</em>", out)


def build(text):
    out, lines, i = [], text.replace("\r\n", "\n").split("\n"), 0
    while i < len(lines):
        line = lines[i]
        if not line.strip():
            i += 1
        elif line.startswith("```"):
            if "```" not in lines[i + 1:]:
                sys.exit(f"guide.md line {i + 1}: a block that starts with three backticks never ends.")
            end = lines.index("```", i + 1)
            out.append("<pre>" + html.escape("\n".join(lines[i + 1:end]), quote=False) + "</pre>")
            i = end + 1
        elif re.match(r"#{1,3} ", line):
            level = line.index(" ")
            out.append(f"<h{level}>{inline(line[level + 1:])}</h{level}>")
            i += 1
        elif line.startswith("|"):
            rows = []
            while i < len(lines) and lines[i].startswith("|"):
                rows.append([cell.strip() for cell in lines[i].strip().strip("|").split("|")])
                i += 1
            body = "".join("<tr>" + "".join(f"<td>{inline(cell)}</td>" for cell in row) + "</tr>" for row in rows[2:])
            out.append("<table><thead><tr>" + "".join(f"<th>{inline(cell)}</th>" for cell in rows[0]) + f"</tr></thead><tbody>{body}</tbody></table>")
        elif re.match(r"(- |\d+\. )", line):
            tag = "ul" if line.startswith("- ") else "ol"
            items = []
            while i < len(lines) and re.match(r"(- |\d+\. )", lines[i]):
                items.append(re.sub(r"^(- |\d+\. )", "", lines[i]))
                i += 1
            out.append(f"<{tag}>" + "".join(f"<li>{inline(item)}</li>" for item in items) + f"</{tag}>")
        else:
            out.append(f"<p>{inline(line)}</p>")
            i += 1
    return HEAD + "\n".join(out) + "\n</body>\n</html>\n"


def prompts(text):
    """Every block the guide tells a person to paste, in order, under the heading it appears beneath."""
    out = ["ALL THE PROMPTS", 'From "Build your own: watch, score, act"', "",
           "Copy everything between the lines. Change the parts in [square brackets] to fit you.", ""]
    heading, number, lines = "", 0, text.replace("\r\n", "\n").split("\n")
    for i, line in enumerate(lines):
        if re.match(r"#{2,3} ", line):
            heading = line.lstrip("# ").strip()
        ask = line.startswith(("**Say this to your assistant:**", "**Then say this:**")) or line.endswith("and paste this:")
        if ask and "```" in lines[i + 1:i + 4]:
            start = lines.index("```", i + 1)
            number += 1
            out += ["", "=" * 70, f"PROMPT {number}: {heading}", "=" * 70, "", *lines[start + 1:lines.index("```", start + 1)], ""]
    return "\n".join(out) + "\n"


def belongs(path):
    """Keeps out what a computer or a run leaves lying about: hidden files, half-written files, caches and a list of someone's own."""
    parts = path.relative_to(HERE).parts
    return path.is_file() and not any(part.startswith((".", "__")) for part in parts) and path.suffix != ".part" and path.name not in ("ledger.js", "profile.js")


def kit_files():
    """Every file in the starter kit, by its path inside the zip. guide.pdf is left out when it hasn't been built."""
    files = {f"watch/{name}": (HERE / name).read_bytes() for name in KIT if (HERE / name).is_file()}
    for folder in ("starter", "sample"):
        for path in sorted((HERE / folder).rglob("*")):
            if belongs(path):
                inside = path.relative_to(HERE / "starter") if folder == "starter" else path.relative_to(HERE)
                files[f"watch/{inside.as_posix()}"] = path.read_bytes()
    return {name: data.replace(b"\r\n", b"\n") if not name.endswith(".pdf") else data for name, data in sorted(files.items())}


def zipped(files):
    out = io.BytesIO()
    with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as kit:
        for name, data in files.items():
            info = zipfile.ZipInfo(name, STAMP)
            info.create_system, info.external_attr = 0, 0  # the same on every kind of computer
            kit.writestr(info, data, zipfile.ZIP_DEFLATED)
    return out.getvalue()


def in_zip(path):
    if not path.is_file():
        return {}
    try:
        with zipfile.ZipFile(path) as kit:
            return {name: kit.read(name) for name in sorted(kit.namelist())}
    except zipfile.BadZipFile:
        return {}


def print_pdf(page, out):
    """Has a browser on this computer print the page. It opens one local file and reaches nothing else."""
    names = ("chrome", "google-chrome", "chromium", "msedge")
    places = (r"C:\Program Files\Google\Chrome\Application\chrome.exe", r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
              "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome")
    browser = next((found for found in map(shutil.which, names) if found), None) or next((place for place in places if Path(place).is_file()), None)
    if not browser:
        sys.exit("No Chrome or Edge was found to print the PDF with.")
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as profile:
        subprocess.run([browser, "--headless=new", "--disable-gpu", f"--user-data-dir={profile}", "--no-pdf-header-footer",
                        f"--print-to-pdf={out}", page.as_uri()], check=True, capture_output=True, timeout=120)


def mark_of(page, pdf):
    """What the PDF was printed from, and the PDF's own fingerprint. The check can't read the PDF's pages. It can tell that
    the page or its styles have changed since the printing, and that the file is the one that was printed."""
    styles = (HERE / "guide.css").read_text(encoding="utf-8").replace("\r\n", "\n")
    return ("guide.pdf was printed from the guide.html and guide.css whose fingerprint is:\n" + hashlib.sha256((page + styles).encode("utf-8")).hexdigest()
            + "\nThe fingerprint of guide.pdf itself is:\n" + hashlib.sha256(pdf).hexdigest() + "\n")


if __name__ == "__main__":
    if sys.argv[1:] not in ([], ["--check"], ["--pdf"]):
        sys.exit("Use: python build_guide.py [--pdf | --check]")
    guide = (HERE / "guide.md").read_text(encoding="utf-8")
    page, asked = build(guide), prompts(guide)
    read = lambda name: (HERE / name).read_text(encoding="utf-8").replace("\r\n", "\n") if (HERE / name).is_file() else ""
    if sys.argv[1:] == ["--check"]:
        stale = [name for name, want in (("guide.html", page), ("starter/All prompts.txt", asked)) if read(name) != want]
        printed = (HERE / "guide.pdf").read_bytes() if (HERE / "guide.pdf").is_file() else b""
        if not printed or read("guide.pdf.txt") != mark_of(page, printed):
            stale.append("guide.pdf (run: python build_guide.py --pdf)")
        if in_zip(HERE / "watch-starter.zip") != kit_files():
            stale.append("watch-starter.zip")
        sys.exit("Out of date: " + ", ".join(stale) + ". Run: python build_guide.py" if stale else 0)
    (HERE / "guide.html").write_text(page, encoding="utf-8", newline="\n")
    (HERE / "starter" / "All prompts.txt").write_text(asked, encoding="utf-8", newline="\n")
    if sys.argv[1:] == ["--pdf"]:
        print_pdf(HERE / "guide.html", HERE / "guide.pdf")
        (HERE / "guide.pdf.txt").write_text(mark_of(page, (HERE / "guide.pdf").read_bytes()), encoding="utf-8", newline="\n")
    (HERE / "watch-starter.zip").write_bytes(zipped(kit_files()))
    print("Built: guide.html, starter/All prompts.txt, watch-starter.zip" + (", guide.pdf" if sys.argv[1:] == ["--pdf"] else "") + ".")
