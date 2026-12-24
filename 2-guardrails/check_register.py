"""Check that every hook is registered, tested and still wanted.

    python check_register.py                                      check the example settings
    python check_register.py --settings ../.claude/settings.json  check your own
    python check_register.py --strict                             also fail on a passed review date

It checks that every hook that runs is registered, that every registered hook runs, and
that a check meant to block when it breaks is set to. It can't tell whether a hook is
attached to the right tools. If you switch one off on purpose, add
switched_off_because = "your reason" to its entry.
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


# The two forms of hook command this check understands. Anything else, such as a second
# command chained on the end, is reported as unreadable.
SCRIPT = r"\$\{CLAUDE_PROJECT_DIR\}/\.claude/([\w./-]+\.py)"
IN_A_SHELL = re.compile(r'python3? +"\$\{?CLAUDE_PROJECT_DIR\}?/\.claude/([\w./-]+\.py)"(?: +[\w./=-]+)*(?: +\|\| +exit 2)?')


def script_of(hook):
    """The script a hook runs, or None if this check can't tell."""
    command, arguments = str(hook.get("command", "")), hook.get("args")
    if arguments is None:
        match = IN_A_SHELL.fullmatch(command)
    else:
        match = command in ("python", "python3") and arguments and re.fullmatch(SCRIPT, str(arguments[0]))
    return match[1] if match and ".." not in match[1] else None


def wired_hooks(settings):
    """({script: the hooks that run it}, commands this check cannot read)"""
    scripts, unreadable = {}, []
    for groups in settings.get("hooks", {}).values():
        for hook in (hook for group in groups for hook in group.get("hooks", [])):
            script = script_of(hook)
            if script:
                scripts.setdefault(script, []).append(hook)
            else:
                unreadable.append(" ".join([str(hook.get("command", "")), *map(str, hook.get("args") or [])]).strip() or f"a hook of type {hook.get('type')}")
    return scripts, unreadable


def check(controls, settings, roots, today):
    """Return (errors, overdue). A script or test may sit in any of the roots."""
    errors, overdue, seen = [], [], set()
    for control in controls:
        name = control.get("id", "(no id)")
        errors += [f"{name}: missing '{field}'" for field in REQUIRED if not control.get(field)]
        if name in seen:
            errors.append(f"{name}: listed twice")
        seen.add(name)
        for field in ("file", "test"):
            if control.get(field) and not any((root / control[field]).is_file() for root in roots):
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
    errors += [f"{script}: runs, but is not in the register" for script in sorted(set(scripts) - registered)]
    errors += [f"cannot check this hook command: {command}" for command in unreadable]
    if settings.get("disableAllHooks"):
        errors.append("the settings switch every hook off")
    for control in controls:
        script = control.get("file")
        if script and script not in scripts and not control.get("switched_off_because"):
            errors.append(f"{control.get('id')}: is in the register, but nothing runs it")
        if control.get("if_it_breaks") == "closed" and any(hook.get("onFailure") != "block" for hook in scripts.get(script, [])):
            errors.append(f"{control.get('id')}: should block if it breaks, but the settings don't say so")
    return errors, overdue


def main(argv=None):
    parser = argparse.ArgumentParser(description="Check the control register.")
    parser.add_argument("--settings", type=Path, default=HERE / "settings.example.json")
    parser.add_argument("--strict", action="store_true")
    options = parser.parse_args(argv)
    register = tomllib.loads((HERE / "control-register.toml").read_text(encoding="utf-8"))
    settings = json.loads(options.settings.read_text(encoding="utf-8"))
    controls = register.get("control", [])
    installed = options.settings.resolve().parent
    errors, overdue = check(controls, settings, [HERE, installed], datetime.date.today())
    personal = installed / "settings.local.json"
    if personal.is_file() and json.loads(personal.read_text(encoding="utf-8")).get("disableAllHooks"):
        errors.append("settings.local.json switches every hook off")
    if options.settings.resolve() != HERE / "settings.example.json":
        errors += [f"{s}: runs, but is not installed" for s in sorted(wired_hooks(settings)[0]) if not (installed / s).is_file()]
    for line in errors:
        print(f"FAIL  {line}")
    for line in overdue:
        print(f"DUE   {line}")
    print(f"{len(controls)} controls, {len(errors)} problems, {len(overdue)} due for review")
    return 1 if errors or (overdue and options.strict) else 0


if __name__ == "__main__":
    sys.exit(main())
