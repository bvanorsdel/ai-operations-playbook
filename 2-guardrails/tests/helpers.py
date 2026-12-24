"""Run a hook the way Claude Code does: JSON on stdin, verdict on stdout."""
import json
import os
import subprocess
import sys
import tempfile
from pathlib import Path

HOOKS = Path(__file__).resolve().parent.parent / "hooks"
# Never write to the real log while testing.
TEST_LOG = str(Path(tempfile.gettempdir()) / "playbook-test-usage-log.jsonl")


def run_hook(name, event, **env):
    payload = event if isinstance(event, str) else json.dumps(event)
    clean = {k: v for k, v in os.environ.items() if k not in ("AGENT_UNATTENDED", "PROTECT_CONFIG")}
    done = subprocess.run(
        [sys.executable, str(HOOKS / name)],
        input=payload, capture_output=True, text=True, encoding="utf-8", env={**clean, "USAGE_LOG": TEST_LOG, **env}, timeout=30,
    )
    try:
        verdict = json.loads(done.stdout)
    except ValueError:
        verdict = done.stdout or None  # some hooks print plain text
    if isinstance(verdict, dict):
        verdict = verdict.get("hookSpecificOutput", verdict)
    return done.returncode, verdict, done.stderr
