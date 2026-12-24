"""Refuse a change whose description leaves out something the next person will need.

    python check_description.py description.md

Run it where nobody can forget to: as a required check on every pull request.
"""
import re
import sys
from pathlib import Path

SECTIONS = ("What changed", "Why", "How to test", "Risks")


def problems(text):
    text = re.sub(r"<!--.*?-->", "", text.replace("\r\n", "\n"), flags=re.S)
    found = []
    pieces = re.split(r"^##[ \t]+(.+?)[ \t]*$", text, flags=re.M)
    bodies = dict(zip((name.casefold() for name in pieces[1::2]), pieces[2::2]))
    for name in SECTIONS:
        body = bodies.get(name.casefold())
        if body is None:
            found.append(f"no '## {name}' section")
        elif not re.sub(r"^(Review|Risk):.*$", "", body, flags=re.M | re.I).strip():
            found.append(f"'## {name}' is empty")
    # Skipping a review is allowed. Skipping it silently isn't.
    if not re.search(r"^Review:[ \t]*(ran|skipped)\b[ \t,:]+[^\s<]", text, re.M | re.I):
        found.append("no 'Review:' line. Write 'Review: ran, <result>' or 'Review: skipped, <reason>'")
    if not re.search(r"^Risk:[ \t]*(low|medium|high)[ \t]*$", text, re.M | re.I):
        found.append("no 'Risk:' line. Write low, medium or high")
    return found


if __name__ == "__main__":
    for stream in (sys.stdout, sys.stderr):
        stream.reconfigure(encoding="utf-8", errors="replace")  # Windows can't print every symbol otherwise
    if len(sys.argv) != 2:
        sys.exit("Usage: python check_description.py description.md")
    result = problems(Path(sys.argv[1]).read_text(encoding="utf-8"))
    for line in result:
        print(f"FAIL  {line}")
    print("This description is ready." if not result else f"{len(result)} to fix.")
    sys.exit(bool(result))
