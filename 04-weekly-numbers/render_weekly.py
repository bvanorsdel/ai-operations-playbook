"""Turn a week's counts into a one-page report with a verdict for each channel.

    python render_weekly.py sample/snapshot.json
    python render_weekly.py sample/snapshot.json --out page.md

An AI gathers the counts. This script does the arithmetic and applies the stop
rules, so the same numbers give the same verdict every week. It recommends, and
a person decides.

Two promises, both covered by tests:
  * Counts only. Anything shaped like an email address, a whole number of 12 or more
    digits, or an unbroken run of 12 or more letters and digits with at least one digit,
    is refused, and the refusal does not repeat it. It cannot recognize a name, a phone
    number or a shorter account id.
  * A number nobody read stays "not read". It is never treated as zero, never
    added into a total, and never used to reach a verdict.
"""
import argparse
import datetime
import json
import os
import re
import sys
import tempfile
import unicodedata
from pathlib import Path

COLUMNS = ("activity", "replies", "signups", "purchases")
EMAIL = re.compile(r"[^\s@]+@[^\s@]+")
ACCOUNT_ID = re.compile(r"[0-9a-f]{8}(-[0-9a-f]{4}){3}-[0-9a-f]{12}|(?=[^\W\d_]*\d)[^\W_]{12,}", re.I)
CONTROL = re.compile(r"[\x00-\x1f\x7f\u2028\u2029]")


def is_personal(text):
    text = unicodedata.normalize("NFKC", text)  # full-width digits are still digits
    return bool(EMAIL.search(text) or ACCOUNT_ID.search(text))


def find_personal(value, path="snapshot"):
    """Where personal data appears. Says where, never what."""
    if isinstance(value, str):
        return [path] if is_personal(value) else []
    if type(value) is int:
        return [path] if abs(value) >= 10**11 else []
    if isinstance(value, list):
        return [hit for i, item in enumerate(value) for hit in find_personal(item, f"{path}[{i}]")]
    if isinstance(value, dict):
        hits = []
        for key, item in value.items():
            safe = "<hidden>" if is_personal(key) else key
            hits += [f"{path}.{safe}"] if is_personal(key) else []
            hits += find_personal(item, f"{path}.{safe}")
        return hits
    return []


def is_count(value):
    return value is None or (type(value) is int and value >= 0)


def is_line(value):
    """One line of ordinary text."""
    return isinstance(value, str) and bool(value.strip()) and not CONTROL.search(value)


def counts(channel, period, columns, where):
    """(the counts, any errors)"""
    found = channel.get(period)
    if not isinstance(found, dict):
        return {}, [f"{where}.{period}: missing"]
    errors = []
    for column in columns:
        if column not in found:
            errors.append(f"{where}.{period}.{column}: missing (use null for 'not read')")
        elif not is_count(found[column]):
            errors.append(f"{where}.{period}.{column}: not a whole number or null")
    return found, errors


def validate_channel(channel, where, names):
    if not isinstance(channel, dict):
        return [f"{where}: not an object"]
    errors = []
    name, weeks = channel.get("name"), channel.get("weeks_of_effort")
    if not is_line(name):
        errors.append(f"{where}.name: must be one line of text")
    elif name != " ".join(name.split()):
        errors.append(f"{where}.name: has extra spaces")
    elif unicodedata.normalize("NFKC", name).casefold() in names:
        errors.append(f"{where}.name: used twice, which could hide a verdict")
    else:
        names.add(unicodedata.normalize("NFKC", name).casefold())
    if weeks is None or not is_count(weeks):
        errors.append(f"{where}.weeks_of_effort: must be a whole number")

    now, problems = counts(channel, "this_week", COLUMNS, where)
    errors += problems
    before, problems = counts(channel, "last_week", COLUMNS, where)
    errors += problems
    ever, problems = counts(channel, "to_date", ("signups", "complaints"), where)
    errors += problems
    if errors:
        return errors

    # Counts that cannot all be true would produce a confident, wrong verdict.
    recent = [week["signups"] for week in (now, before) if week["signups"] is not None]
    if ever["signups"] is not None and ever["signups"] < sum(recent):
        errors.append(f"{where}.to_date.signups: lower than the last two weeks added together")
    active = sum(1 for week in (now, before) if week["activity"])
    if weeks < active:
        errors.append(f"{where}.weeks_of_effort: {weeks}, but there was activity in {active} week(s)")
    return errors


def validate(snapshot):
    if not isinstance(snapshot, dict):
        return ["snapshot: not an object"]
    errors = [f"{where}: looks like an email address or account id" for where in find_personal(snapshot)]
    if errors:
        return errors
    try:
        start, end = (datetime.date.fromisoformat(snapshot[day]) for day in ("week_start", "week_end"))
        if (end - start).days != 6:
            errors.append("snapshot.week_end: must be six days after week_start")
    except (KeyError, TypeError, ValueError):
        errors.append("snapshot: week_start and week_end must be dates like 2027-03-01")
    rules = snapshot.get("rules")
    limit = rules.get("weeks_before_stop") if isinstance(rules, dict) else None
    if not limit or not is_count(limit):
        errors.append("snapshot.rules.weeks_before_stop: must be 1 or more")
    for field in ("try_next", "gaps"):
        lines = snapshot.get(field, [])
        if not isinstance(lines, list) or not all(is_line(line) for line in lines):
            errors.append(f"snapshot.{field}: must be a list of one-line notes")
    channels = snapshot.get("channels")
    if not isinstance(channels, list) or not channels:
        return errors + ["snapshot.channels: must be a list with at least one channel"]
    names = set()
    for i, channel in enumerate(channels):
        errors += validate_channel(channel, f"snapshot.channels[{i}]", names)
    return errors


def verdict(channel, rules):
    """The stop rules, agreed before the results came in."""
    signups, complaints = channel["to_date"]["signups"], channel["to_date"]["complaints"]
    weeks, limit = channel["weeks_of_effort"], rules["weeks_before_stop"]
    if complaints:  # one complaint is enough, whatever else is missing
        return f"PAUSE NOW: {complaints} complaint(s)"
    unknown = " (complaints not read)" if complaints is None else ""
    if signups is None:
        return f"NO VERDICT: sign-ups not read{unknown}"
    if signups > 0:
        return f"KEEP: {signups} sign-ups to date{unknown}"
    if weeks == 0:
        return f"NOT STARTED{unknown}"
    if weeks >= limit:
        return f"STOP unless someone argues for it: {weeks} weeks of effort, no sign-ups{unknown}"
    return f"TOO EARLY: week {weeks} of {limit}, no sign-ups yet{unknown}"


def plain(text):
    """Keep supplied words as words: no table breaks, links, images or HTML."""
    text = re.sub(r"([\\|\[\]<>*_`#!~])", r"\\\1", text)
    # GitHub turns a bare web address into a link, unless its punctuation is marked as plain.
    return re.sub(r"(?i)(www)\.", r"\1\\.", text.replace("://", "\\://"))


def show(value):
    return "not read" if value is None else f"{value:,}"


def change(now, before):
    if now is None or before is None:
        return "?"
    return f"{now - before:+d}" if now != before else "0"


def total(channels, period, column):
    values = [channel[period][column] for channel in channels]
    return None if None in values else sum(values)


def table(header, rows):
    return "\n".join("| " + " | ".join(row) + " |" for row in [header, ["---"] * len(header), *rows])


def bullets(items, empty):
    return "\n".join(f"- {item}" for item in list(items) or [empty])


def render(snapshot):
    errors = validate(snapshot)
    if errors:
        raise ValueError("snapshot refused:\n  " + "\n  ".join(errors))
    channels, rules = snapshot["channels"], snapshot["rules"]
    verdicts = {channel["name"]: verdict(channel, rules) for channel in channels}
    calls = [f"{plain(name)}: {text}" for name, text in verdicts.items() if text.startswith(("STOP", "PAUSE"))]

    totals = [
        [label, show(total(channels, "this_week", column)), show(total(channels, "last_week", column)),
         change(total(channels, "this_week", column), total(channels, "last_week", column))]
        for column, label in (("replies", "Replies"), ("signups", "Sign-ups"), ("purchases", "Purchases"))
    ]
    rows = [
        [plain(channel["name"]), *(show(channel["this_week"][column]) for column in COLUMNS),
         change(channel["this_week"]["signups"], channel["last_week"]["signups"]), verdicts[channel["name"]]]
        for channel in channels
    ]
    return "\n\n".join([
        f"# Weekly numbers: {snapshot['week_start']} to {snapshot['week_end']}",
        "Counts only.",
        "## Decisions due",
        bullets(calls, "None this week."),
        "## Totals",
        table(["", "This week", "Last week", "Change"], totals),
        "## By channel",
        table(["Channel", "Activity", "Replies", "Sign-ups", "Purchases", "Sign-ups vs last week", "Verdict"], rows),
        "## Try next",
        bullets(map(plain, snapshot.get("try_next", [])), "Nothing new this week."),
        "## Gaps",
        bullets(map(plain, snapshot.get("gaps", [])), "None."),
    ]) + "\n"


def no_repeats(pairs):
    """JSON keeps the last of two equal keys. Refuse them, so nothing is dropped unseen."""
    if len({key for key, _ in pairs}) != len(pairs):
        raise ValueError("a field is written twice")
    return dict(pairs)


def write(path, page):
    """Write a copy, then swap it in, so a crash never leaves half a page."""
    handle, copy = tempfile.mkstemp(prefix="weekly-", suffix=".tmp", dir=path.resolve().parent)
    try:
        with os.fdopen(handle, "w", encoding="utf-8", newline="\n") as target:
            target.write(page)
        os.replace(copy, path)
    finally:
        Path(copy).unlink(missing_ok=True)


def main(argv=None):
    parser = argparse.ArgumentParser(description="Render the weekly numbers page.")
    parser.add_argument("snapshot")
    parser.add_argument("--out")
    options = parser.parse_args(argv)
    try:
        snapshot = json.loads(Path(options.snapshot).read_text(encoding="utf-8"), object_pairs_hook=no_repeats)
    except (OSError, ValueError):
        # The parser's own message can quote the file, so it is not repeated.
        print("Cannot read the snapshot, or it is not valid JSON with each field written once.", file=sys.stderr)
        return 1
    try:
        page = render(snapshot)
    except ValueError as error:
        print(error, file=sys.stderr)
        return 1
    if options.out:
        out = Path(options.out)
        if out.exists() and out.samefile(options.snapshot):
            print("That would replace the snapshot with the page. Choose another name for --out.", file=sys.stderr)
            return 1
        write(out, page)
    else:
        sys.stdout.reconfigure(encoding="utf-8")
        print(page, end="")
    return 0


if __name__ == "__main__":
    sys.exit(main())
