"""Say how risky a change is, from the files it touches.

    python change_risk.py billing/invoice.py help/refunds.md
"""
import fnmatch
import sys
import tomllib
from pathlib import Path

LEVELS = ("low", "medium", "high")
LIST = Path(__file__).resolve().parent / "change-risk.toml"


def load(path=LIST):
    rules = tomllib.loads(Path(path).read_text(encoding="utf-8"))
    for level in [rules["unlisted"], *(area["level"] for area in rules["area"])]:
        if level not in LEVELS:
            raise ValueError(f"'{level}' isn't a risk level")
    return rules


def rate(files, rules):
    """Return (level, names of the areas that decided it). No files means nobody knows, so it's high."""
    if not files:
        return "high", ["The full list of files isn't known, or one was renamed"]
    found = {}
    for name in files:
        name = name.replace("\\", "/").removeprefix("./").casefold()
        areas = [a for a in rules["area"] if any(fnmatch.fnmatchcase(name, p.casefold()) for p in a["paths"])]
        # The level for unlisted files is only for files that no area lists.
        for level, why in [(a["level"], a["name"]) for a in areas] or [(rules["unlisted"], "Not on the list")]:
            found.setdefault(level, []).append(why)
    worst = max(found, key=LEVELS.index)
    return worst, sorted(set(found[worst]))


if __name__ == "__main__":
    level, reasons = rate(sys.argv[1:], load())
    print(level + (f": {', '.join(reasons)}" if reasons else ""))
