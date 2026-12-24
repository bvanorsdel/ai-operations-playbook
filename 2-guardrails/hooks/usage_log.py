"""Keep a small log of which skills run and which checks step in.

Claude Code hooks: PostToolUse on the Skill tool, for skills the AI chooses, and
UserPromptExpansion, for ones a person types with a slash. The other hooks here also call
note() when they stop something. usage_report.py reads the log.

It records the time, the kind of event and a name. It never records what was
asked, what was typed or which file was open.

It fails open: a log should never stop someone from working.
"""
import datetime
import json
import os
import sys
from pathlib import Path


def log_path():
    return Path(os.environ.get("USAGE_LOG") or Path.home() / ".claude" / "usage-log.jsonl")


def note(kind, name):
    try:
        path = log_path()
        path.parent.mkdir(parents=True, exist_ok=True)
        when = datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds")
        with path.open("a", encoding="utf-8") as log:
            log.write(json.dumps({"when": when, "kind": kind, "name": str(name)[:100]}) + "\n")
    except Exception:
        pass  # fail open: see the note at the top


def main():
    try:
        event = json.load(sys.stdin)
        if event.get("tool_name") == "Skill":
            name = (event.get("tool_input") or {}).get("skill")
        else:
            name = event.get("command_name")
        if name:
            note("skill", str(name).lstrip("/"))
    except Exception:
        pass
    return 0


if __name__ == "__main__":
    sys.exit(main())
