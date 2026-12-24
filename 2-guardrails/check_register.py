"""Check that every hook is registered, tested and still wanted.

    python check_register.py                                      check the example settings
    python check_register.py --settings ../.claude/settings.json  check your own
    python check_register.py --strict                             also fail on a passed review date
"""
import argparse
import datetime
import json
import re
import sys
import tomllib
from pathlib import Path

HERE = Path(__file__).resolve().parent
REQUIRED = ("id", "file", "test", "owner", "why", "retire_when", "review_by", "if_it_breaks")


# The one form of hook command this check understands: python, then a script in the
# project's .claude folder, then plain arguments and an optional "|| exit 2". Anything
# else, such as a second command chained on the end, is reported as unreadable.
COMMAND = re.compile(
    r'python3? +"?\$\{?CLAUDE_PROJECT_DIR\}?"?/\.claude/([\w./-]+\.py)"?(?: +[\w./=-]+)*(?: +\|\| +exit 2)?'
)


def wired_hooks(settings):
    """(scripts the settings run, commands this check cannot read)"""
    scripts, unreadable = set(), []
    for groups in settings.get("hooks", {}).values():
        for group in groups:
            for hook in group.get("hooks", []):
                command = str(hook.get("command", ""))
                match = COMMAND.fullmatch(command)
                if match:
                    scripts.add(match[1])
                else:
                    unreadable.append(command or f"a hook of type {hook.get('type')}")
    return scripts, unreadable


def check(controls, settings, root, today):
    """Return (errors, overdue)."""
    errors, overdue, seen = [], [], set()
    for control in controls:
        name = control.get("id", "(no id)")
        errors += [f"{name}: missing '{field}'" for field in REQUIRED if not control.get(field)]
        if name in seen:
            errors.append(f"{name}: listed twice")
        seen.add(name)
        for field in ("file", "test"):
            if control.get(field) and not (root / control[field]).is_file():
                errors.append(f"{name}: {field} '{control[field]}' does not exist")
        if control.get("if_it_breaks") not in (None, "open", "closed"):
            errors.append(f"{name}: if_it_breaks must be 'open' or 'closed'")
        review_by = control.get("review_by")
        if review_by and type(review_by) is not datetime.date:
            errors.append(f"{name}: review_by must be a plain date without quotes, like 2027-06-30")
        elif review_by and review_by < today:
            overdue.append(f"{name}: review was due {review_by}")

    scripts, unreadable = wired_hooks(settings)
    registered = {control.get("file") for control in controls}
    errors += [f"{script}: runs, but is not in the register" for script in sorted(scripts - registered)]
    errors += [f"cannot check this hook command: {command}" for command in unreadable]
    return errors, overdue


def main(argv=None):
    parser = argparse.ArgumentParser(description="Check the control register.")
    parser.add_argument("--settings", type=Path, default=HERE / "settings.example.json")
    parser.add_argument("--strict", action="store_true")
    options = parser.parse_args(argv)
    register = tomllib.loads((HERE / "control-register.toml").read_text(encoding="utf-8"))
    settings = json.loads(options.settings.read_text(encoding="utf-8"))
    controls = register.get("control", [])
    errors, overdue = check(controls, settings, HERE, datetime.date.today())
    if options.settings.resolve() != HERE / "settings.example.json":
        installed = options.settings.resolve().parent
        errors += [f"{s}: runs, but is not installed" for s in sorted(wired_hooks(settings)[0]) if not (installed / s).is_file()]
    for line in errors:
        print(f"FAIL  {line}")
    for line in overdue:
        print(f"DUE   {line}")
    print(f"{len(controls)} controls, {len(errors)} problems, {len(overdue)} due for review")
    return 1 if errors or (overdue and options.strict) else 0


if __name__ == "__main__":
    sys.exit(main())
