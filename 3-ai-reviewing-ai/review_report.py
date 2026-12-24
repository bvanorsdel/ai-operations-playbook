"""How many of each AI reviewer's findings are real, and how late do findings still turn up?

    python review_report.py sample/outcomes.jsonl
    python review_report.py sample/outcomes.jsonl --audit 10

--audit draws a random set of the judged findings and hides who raised them and the
recorded result, so a person can judge them independently and compare by id. That works
only if the ids and summaries don't give the answer away. The set changes daily. Use
--seed to draw an earlier set again.

It only sees findings. A change with none, or a last round that found nothing, isn't
in the file, so this can't tell you how many rounds a change took.
"""
import argparse
import datetime
import json
import random
import statistics
import sys
from collections import Counter, defaultdict
from pathlib import Path

REAL = {"fixed", "deferred", "risk_accepted"}
WRONG = {"false_positive"}
NOT_JUDGED = {"already_fixed", "needs_person"}
WORDS = ("id", "reviewer", "severity", "result", "summary")
NUMBERS = ("change", "round")
SERIOUS = {"high", "critical"}
SMALL_SAMPLE = 20


def percent(part, whole):
    """Rounded, but 100% only when there were no misses."""
    return "100%" if part == whole else f"{min(99, round(100 * part / whole))}%"


def no_repeats(pairs):
    if len({key for key, _ in pairs}) != len(pairs):
        raise ValueError("a field is written twice")
    return dict(pairs)


def load(path):
    rows, seen, reviewers = [], set(), {}
    for number, line in enumerate(Path(path).read_text(encoding="utf-8").splitlines(), 1):
        if not line.strip():
            continue
        try:
            row = json.loads(line, object_pairs_hook=no_repeats)
        except ValueError as error:
            raise ValueError(f"line {number}: {error}") from None
        if not isinstance(row, dict):
            raise ValueError(f"line {number}: not an object")
        for field in WORDS:
            if not isinstance(row.get(field), str) or not row[field].strip():
                raise ValueError(f"line {number}: '{field}' is missing or is not text")
            if row[field] != " ".join(row[field].split()):
                raise ValueError(f"line {number}: '{field}' has extra spaces or more than one line")
        for field in NUMBERS:
            if type(row.get(field)) is not int or row[field] < 1:
                raise ValueError(f"line {number}: '{field}' is missing or is not a whole number")
        if row["id"] in seen:
            raise ValueError(f"line {number}: id '{row['id']}' is used twice")
        seen.add(row["id"])
        if row["result"] not in REAL | WRONG | NOT_JUDGED:
            raise ValueError(f"line {number}: unknown result '{row['result']}'")
        if reviewers.setdefault(row["reviewer"].casefold(), row["reviewer"]) != row["reviewer"]:
            raise ValueError(f"line {number}: reviewer '{row['reviewer']}' is written two ways")
        if row["result"] == "deferred" and not row.get("link"):
            raise ValueError(f"line {number}: a deferred finding needs a 'link' to the work that will fix it")
        if row["result"] == "risk_accepted" or (row["result"] == "deferred" and row["severity"].casefold() in SERIOUS):
            if not row.get("approved_by"):
                raise ValueError(f"line {number}: a person has to agree to this. Say who, in 'approved_by'")
        rows.append(row)
    return rows


def by_reviewer(rows):
    counts = defaultdict(Counter)
    for row in rows:
        kind = "real" if row["result"] in REAL else "wrong" if row["result"] in WRONG else "not_judged"
        counts[row["reviewer"]][kind] += 1
    return counts


def report(rows):
    if not rows:
        return "No findings recorded."
    lines = ["Reviewer      Real / judged   Share   Not judged"]
    for name, count in sorted(by_reviewer(rows).items()):
        judged = count["real"] + count["wrong"]
        share = percent(count["real"], judged) if judged else "n/a"
        note = "   small sample" if judged < SMALL_SAMPLE else ""
        lines.append(f"{name:<14}{count['real']:>4} / {judged:<9}{share:>5}{count['not_judged']:>9}{note}")

    rounds = defaultdict(int)
    for row in rows:
        rounds[row["change"]] = max(rounds[row["change"]], row["round"])
    lines += [
        "",
        f"{len(rows)} findings on {len(rounds)} changes.",
        f"Last round with a finding: median {statistics.median(rounds.values()):g}, most {max(rounds.values())}.",
        "",
        "Results are as recorded by whoever handled the finding. Use --audit to have a person check.",
    ]
    return "\n".join(lines)


def audit(rows, size, seed):
    judged = [row for row in rows if row["result"] in REAL | WRONG]
    drawn = random.Random(seed).sample(judged, min(size, len(judged)))
    lines = [f"Judge each finding real or wrong before looking at the recorded result. Seed: {seed}", ""]
    lines += [f"[ ] {r['id']}  change {r['change']}, {r['severity']}: {r['summary']}" for r in drawn]
    return "\n".join(lines)


def main(argv=None):
    parser = argparse.ArgumentParser(description="Report on AI reviewer findings.")
    parser.add_argument("file")
    parser.add_argument("--audit", type=int, metavar="N", help="draw N findings for a person to judge")
    parser.add_argument("--seed", default=datetime.date.today().isoformat())
    options = parser.parse_args(argv)
    if options.audit is not None and options.audit < 1:
        parser.error("--audit must be at least 1")
    try:
        rows = load(options.file)
    except (OSError, ValueError, KeyError) as error:
        print(f"Cannot read {options.file}: {error}", file=sys.stderr)
        return 1
    print(audit(rows, options.audit, options.seed) if options.audit else report(rows))
    return 0


if __name__ == "__main__":
    for stream in (sys.stdout, sys.stderr):
        stream.reconfigure(encoding="utf-8", errors="replace")  # Windows can't print every symbol otherwise
    sys.exit(main())
