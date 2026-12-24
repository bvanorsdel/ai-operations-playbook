"""Find links in your documents that point at something that's gone.

    python checks/doc_links.py path/to/project

A person who meets a dead link shrugs. An AI may guess what the page said, or work
from an old copy. This checks links between files, and to headings inside them. It
doesn't check web addresses. This repo runs it on itself.
"""
import re
import sys
import urllib.parse
from pathlib import Path

SKIP = {".git", "node_modules", ".venv"}
LINK = re.compile(r"\]\(\s*<?([^)\s>]+)>?(?:\s+\"[^\"]*\")?\s*\)")


def prose(text):
    """The text without code, where a link is only an example."""
    return re.sub(r"`[^`\n]*`", "", re.sub(r"^(```|~~~).*?^\1", "", text, flags=re.S | re.M))


def headings(path):
    """The names GitHub gives a page's headings."""
    names, seen = set(), {}
    text = re.sub(r"^(```|~~~).*?^\1", "", path.read_text(encoding="utf-8"), flags=re.S | re.M)
    for title in re.findall(r"^#{1,6}\s+(.+?)\s*#*$", text, re.M):
        title = re.sub(r"\[([^\]]*)\]\([^)]*\)", r"\1", title)
        name = re.sub(r"[^\w\- ]", "", title.lower()).replace(" ", "-")
        count = seen.get(name, 0)
        seen[name] = count + 1
        names.add(f"{name}-{count}" if count else name)
    return names


def dead_links(root):
    found = []
    for page in sorted(p for p in root.rglob("*.md") if not SKIP & set(p.relative_to(root).parts)):
        for link in LINK.findall(prose(page.read_text(encoding="utf-8"))):
            if re.match(r"[a-z][a-z0-9+.-]*:|//", link, re.I):
                continue
            where, _, heading = urllib.parse.unquote(link).partition("#")
            where = where.partition("?")[0]
            target = (root / where.lstrip("/") if where.startswith("/") else page.parent / where) if where else page
            name = page.relative_to(root).as_posix()
            if not target.exists():
                found.append(f"{name}: {link} doesn't exist")
            elif heading and target.suffix == ".md" and heading not in headings(target):
                found.append(f"{name}: {link} has no such heading")
    return found


if __name__ == "__main__":
    folder = Path(sys.argv[1] if len(sys.argv) > 1 else ".")
    if not folder.is_dir():
        sys.exit(f"{folder} isn't a folder")
    result = dead_links(folder)
    print("\n".join([*(f"FAIL  {line}" for line in result), f"{len(result)} dead links"]))
    sys.exit(bool(result))
