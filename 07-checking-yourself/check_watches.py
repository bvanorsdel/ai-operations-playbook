"""Check that every watch is complete, and show the ones that are due.

    python check_watches.py                      check watch-list.md
    python check_watches.py --due                also list what needs a look today
    python check_watches.py --file mine.md --today 2027-01-15

A watch that is due is not a failure. A watch nobody can act on is.
"""
import argparse
import datetime
import re
import sys
from pathlib import Path

FIELDS = ("watching", "check", "closes", "becomes work", "next", "owner", "added")


def read(text):
    """Return (watches, problems) for the part under '## Open'."""
    sections = re.split(r"^## +(.+?) *$", text, flags=re.M)
    openings = [body for name, body in zip(sections[1::2], sections[2::2]) if name.casefold() == "open"]
    if len(openings) != 1:
        return [], ["the list needs exactly one '## Open' heading"]
    head, *pieces = re.split(r"^### +", openings[0], flags=re.M)
    watches, problems = [], []
    if head.strip():
        problems.append(f"this text under 'Open' belongs to no watch: '{head.strip().splitlines()[0][:60]}'")
    for piece in pieces:
        title, _, body = piece.partition("\n")
        title, watch = title.strip(), {}
        for line in filter(str.strip, body.splitlines()):
            match = re.match(r"- ([a-z ]+?):\s*(.*)$", line)
            if not match or match[1] not in FIELDS:
                problems.append(f"{title}: can't read this line: '{line.strip()[:60]}'")
            elif match[1] in watch:
                problems.append(f"{title}: '{match[1]}' is there twice")
            else:
                watch[match[1]] = match[2].strip()
        problems += [f"{title}: missing '{field}'" for field in FIELDS if not watch.get(field)]
        for field in ("next", "added"):
            if watch.get(field):
                try:
                    if not re.fullmatch(r"\d{4}-\d\d-\d\d", watch[field]):
                        raise ValueError
                    watch[field] = datetime.date.fromisoformat(watch[field])
                except ValueError:
                    problems.append(f"{title}: '{field}' must be a date like 2027-01-15")
                    watch[field] = None
        watches.append({"title": title, **watch})
    titles = [w["title"] for w in watches]
    problems += [f"{t}: listed twice" for t in sorted({t for t in titles if titles.count(t) > 1})]
    return watches, problems


def main(argv=None):
    parser = argparse.ArgumentParser(description="Check a watch list and show what's due.")
    parser.add_argument("--file", type=Path, default=Path(__file__).resolve().parent / "watch-list.md")
    parser.add_argument("--due", action="store_true")
    parser.add_argument("--today", type=datetime.date.fromisoformat, default=datetime.date.today())
    options = parser.parse_args(argv)
    watches, problems = read(options.file.read_text(encoding="utf-8"))
    for line in problems:
        print(f"FAIL  {line}")
    due = sorted((w for w in watches if w.get("next") and w["next"] <= options.today), key=lambda w: w["next"])
    if options.due:
        for w in due:
            print(f"DUE   {w['next']}  {w.get('owner')}: {w['title']}\n      {w.get('check')}")
    print(f"{len(watches)} watches, {len(problems)} problems, {len(due)} due")
    return int(bool(problems))


if __name__ == "__main__":
    for stream in (sys.stdout, sys.stderr):
        stream.reconfigure(encoding="utf-8", errors="replace")  # Windows can't print every symbol otherwise
    sys.exit(main())
