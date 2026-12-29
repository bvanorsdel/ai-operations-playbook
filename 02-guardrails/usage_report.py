"""Show which skills run, which checks step in, and which never do.

    python usage_report.py                                   the last 30 days
    python usage_report.py --days 90 --skills ~/.claude/skills

Something that never shows up is a candidate for removal. It isn't proof: a check
that has never stopped anything may be the one that matters most.
"""
import argparse
import collections
import datetime
import json
import sys
import tomllib
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE / "hooks"))
from usage_log import log_path  # noqa: E402


def read(path, since):
    """Return (entries since then, lines that couldn't be read)."""
    entries, bad = [], 0
    if not path.is_file():
        return entries, bad
    for line in path.read_text(encoding="utf-8", errors="replace").splitlines():
        try:
            entry = json.loads(line)
            when = datetime.datetime.fromisoformat(entry["when"])
            if when >= since:
                entries.append((entry["kind"], entry["name"], when))
        except (ValueError, KeyError, TypeError):
            bad += 1
    return entries, bad


def report(entries, known):
    lines = []
    for kind, title in (("skill", "Skills that ran"), ("stopped", "Checks that stepped in")):
        counts = collections.Counter(name for k, name, _ in entries if k == kind)
        last = {name: max(w for k, n, w in entries if (k, n) == (kind, name)) for name in counts}
        lines += [title, *(f"  {name:28}{n:>5}   last {last[name]:%Y-%m-%d}" for name, n in counts.most_common())]
        lines += ["  none"] if not counts else []
        lines += [f"  {name:28}    0   never in this period" for name in sorted(known[kind] - set(counts))] + [""]
    return "\n".join(lines).rstrip()


def main(argv=None):
    parser = argparse.ArgumentParser(description="Show what your skills and checks actually do.")
    parser.add_argument("--days", type=int, default=30)
    parser.add_argument("--file", type=Path, default=None)
    parser.add_argument("--skills", type=Path, default=Path(".claude/skills"), help="the folder that holds your skills")
    options = parser.parse_args(argv)
    register = tomllib.loads((HERE / "control-register.toml").read_text(encoding="utf-8"))
    skills = options.skills.expanduser()
    known = {
        "skill": {p.parent.name for p in skills.glob("*/SKILL.md")},
        "stopped": {c["id"] for c in register["control"] if c.get("reports_to_log")},
    }
    since = datetime.datetime.now(datetime.timezone.utc) - datetime.timedelta(days=options.days)
    entries, bad = read(options.file or log_path(), since)
    print(f"The last {options.days} days\n\n{report(entries, known)}")
    if bad:
        print(f"\n{bad} lines couldn't be read.")
    return 0


if __name__ == "__main__":
    for stream in (sys.stdout, sys.stderr):
        stream.reconfigure(encoding="utf-8", errors="replace")  # Windows can't print every symbol otherwise
    sys.exit(main())
