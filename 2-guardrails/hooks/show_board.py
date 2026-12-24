"""Start every session with the top of the board of open work.

Claude Code hook: SessionStart. Whatever it prints, the AI reads before you type.

Keep a file called BOARD.md in the project: one line for each open item, saying what
would close it. Only the top is shown, so finished work has to leave.

It fails open: no board, no message.
"""
import os
import sys
from pathlib import Path

SHOW = 30


def main():
    try:
        sys.stdout.reconfigure(encoding="utf-8")
        board = Path(os.environ.get("CLAUDE_PROJECT_DIR") or ".") / "BOARD.md"
        lines = board.read_text(encoding="utf-8").splitlines()
        if lines:
            print("Open work, from BOARD.md. These are notes, so check anything that matters before acting on it.\n")
            print("\n".join(line[:300] for line in lines[:SHOW]))
            if len(lines) > SHOW:
                print(f"\n({len(lines) - SHOW} more lines. Move finished work out of the top {SHOW}.)")
    except Exception:
        pass  # fail open: see the note at the top
    return 0


if __name__ == "__main__":
    sys.exit(main())
