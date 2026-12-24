"""Fail if an AI instruction file has grown too big to be read whole.

    python checks/instruction_size.py path/to/project

Some tools stop reading a long instruction file partway and don't say so. The hook
memory_budget.py catches this while the AI is editing. This one runs with your other
automatic checks, so it also catches a person, or another tool. Both use the same limits.
"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "hooks"))
from memory_budget import BUDGETS, problems  # noqa: E402

SKIP = {".git", "node_modules", ".venv", "dist", "build"}


def main(argv):
    root = Path(argv[0] if argv else ".")
    if not root.is_dir():
        sys.exit(f"{root} isn't a folder")
    files = [p for name in BUDGETS for p in sorted(root.rglob(name)) if not SKIP & set(p.relative_to(root).parts)]
    failed = 0
    for path in files:
        found = problems(path.read_bytes(), BUDGETS[path.name])
        failed += bool(found)
        print(f"{'FAIL' if found else 'ok  '}  {path.relative_to(root).as_posix()}{': ' + '; '.join(found) if found else ''}")
    print(f"{len(files)} instruction files, {failed} too big")
    return int(bool(failed))


if __name__ == "__main__":
    for stream in (sys.stdout, sys.stderr):
        stream.reconfigure(encoding="utf-8", errors="replace")  # Windows can't print every symbol otherwise
    sys.exit(main(sys.argv[1:]))
