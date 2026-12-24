"""Hold an always-loaded instruction or memory file to a size limit.

Claude Code hook: PostToolUse, on file edits.

A file that loads into every session costs a little attention every time, and
past a certain size some tools cut off the end without saying so. The edit has
already happened when this runs, so it reports the problem back to the AI, which
then trims the file in the same turn.

It sees edits made with the AI's file tools. It doesn't see a file changed by a typed
command, so run checks/instruction_size.py with your other automatic checks too.

It fails open: a housekeeping check should never stop someone from working.
"""
import json
import sys
from pathlib import Path

try:
    from usage_log import note
except ImportError:  # copied without the log, which is fine
    def note(*_):
        pass

# file name -> limits. Set these below the point where your tools truncate.
BUDGETS = {
    "MEMORY.md": {"bytes": 12_000, "lines": 90, "line_length": 220},
    "AGENTS.md": {"bytes": 27_000},
    "CLAUDE.md": {"bytes": 27_000},
}


def problems(raw, budget):
    lines = raw.decode("utf-8", errors="replace").splitlines()
    size = len(raw)
    found = []
    if size > budget.get("bytes", size):
        found.append(f"{size:,} bytes (limit {budget['bytes']:,})")
    if len(lines) > budget.get("lines", len(lines)):
        found.append(f"{len(lines)} lines (limit {budget['lines']})")
    longest = budget.get("line_length")
    if longest:
        found += [
            f"line {number} has {len(line)} characters (limit {longest})"
            for number, line in enumerate(lines, 1)
            if len(line) > longest
        ][:5]
    return found


def main():
    try:
        event = json.loads(sys.stdin.buffer.read().decode("utf-8"))  # paths can hold any letter
        path = Path((event.get("tool_input") or {}).get("file_path") or "")
        budget = next((limits for name, limits in BUDGETS.items() if name.lower() == path.name.lower()), None)
        found = problems(path.read_bytes(), budget) if budget else []
    except Exception:
        return 0  # fail open: see the note at the top
    if not found:
        return 0
    note("stopped", "memory-budget")
    print(
        f"{path.name} is over its limit: {'; '.join(found)}. Fix it now: move detail to a "
        "file that is read only when needed, and leave a one-line pointer. Do not delete "
        "a safety rule to make room.",
        file=sys.stderr,
    )
    return 2


if __name__ == "__main__":
    sys.exit(main())
