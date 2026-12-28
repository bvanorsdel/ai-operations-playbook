"""Turns guide.md into guide.html, a page that prints well. Run it after changing the guide: python build_guide.py

It reads a small part of Markdown, the part the guide uses: headings, paragraphs, lists, tables, fenced blocks,
bold, italics, code and links. Everything else is shown as plain text.
"""
import html
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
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
<p class="print">To keep a copy, print this page and choose "Save as PDF". The same words are in <a href="https://github.com/bvanorsdel/ai-operations-playbook/blob/main/14-watch-score-act/guide.md">guide.md</a>, which is the easier form for an AI assistant to read.</p>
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
        elif re.match(r"#{1,2} ", line):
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


if __name__ == "__main__":
    if sys.argv[1:] not in ([], ["--check"]):
        sys.exit("Use: python build_guide.py [--check]")
    page = build((HERE / "guide.md").read_text(encoding="utf-8"))
    if sys.argv[1:] == ["--check"]:
        sys.exit(0 if (HERE / "guide.html").read_text(encoding="utf-8").replace("\r\n", "\n") == page else "guide.html is out of date. Run: python build_guide.py")
    (HERE / "guide.html").write_text(page, encoding="utf-8", newline="\n")
    print("guide.html written.")
