"""Run a hook the way Claude Code does: JSON on stdin, verdict on stdout."""
import json
import os
import subprocess
import sys
from pathlib import Path

HOOKS = Path(__file__).resolve().parent.parent / "hooks"


def run_hook(name, event, **env):
    payload = event if isinstance(event, str) else json.dumps(event)
    clean = {k: v for k, v in os.environ.items() if k not in ("AGENT_UNATTENDED", "PROTECT_CONFIG")}
    done = subprocess.run(
        [sys.executable, str(HOOKS / name)],
        input=payload, capture_output=True, text=True, encoding="utf-8", env={**clean, **env}, timeout=30,
    )
    verdict = json.loads(done.stdout)["hookSpecificOutput"] if done.stdout else None
    return done.returncode, verdict, done.stderr
