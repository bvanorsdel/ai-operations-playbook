"""Let a number go down but never up.

    python checks/ratchet.py "lint warnings" 269          compare with the saved number
    python checks/ratchet.py "lint warnings" 262 --save   save a lower one

Use it when you can't fix everything today: warnings, the length of your biggest
file, tests that are switched off. Nobody has to clean up the old ones, but nobody
can add to them. The numbers live in ratchet.json, which you keep with your project.
"""
import argparse
import json
import sys
from pathlib import Path


def main(argv=None):
    parser = argparse.ArgumentParser(description="Let a number go down but never up.")
    parser.add_argument("name")
    parser.add_argument("count", type=int)
    parser.add_argument("--save", action="store_true", help="save the count, if it's lower")
    parser.add_argument("--file", type=Path, default=Path("ratchet.json"))
    options = parser.parse_args(argv)
    saved = json.loads(options.file.read_text(encoding="utf-8")) if options.file.is_file() else {}
    limit = saved.get(options.name)
    if limit is not None and options.count > limit:
        print(f"FAIL  {options.name}: {options.count}, up from {limit}. Fix the new ones.")
        return 1
    if options.save:
        saved[options.name] = options.count
        options.file.write_text(json.dumps(saved, indent=2, sort_keys=True) + "\n", encoding="utf-8")
        print(f"saved  {options.name}: {options.count}")
        return 0
    if limit is None:
        print(f"FAIL  {options.name}: nothing saved yet. Run it once with --save.")
        return 1
    print(f"ok    {options.name}: {options.count}" + (f", down from {limit}. Save it with --save" if options.count < limit else ""))
    return 0


if __name__ == "__main__":
    for stream in (sys.stdout, sys.stderr):
        stream.reconfigure(encoding="utf-8", errors="replace")  # Windows can't print every symbol otherwise
    sys.exit(main())
