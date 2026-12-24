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
    worst, why = rules["unlisted"], []
    for area in rules["area"]:
        if any(fnmatch.fnmatchcase(f.replace("\\", "/").casefold(), p.casefold()) for f in files for p in area["paths"]):
            if LEVELS.index(area["level"]) > LEVELS.index(worst):
                worst, why = area["level"], []
            if area["level"] == worst:
                why.append(area["name"])
    return worst, why


if __name__ == "__main__":
    level, reasons = rate(sys.argv[1:], load())
    print(level + (f": {', '.join(reasons)}" if reasons else ""))
