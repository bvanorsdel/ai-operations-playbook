"""Run every example's tests, then check that the control register is complete."""
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
# Named one by one, so that a suite that goes missing is a failure.
SUITES = ("2-guardrails", "3-ai-reviewing-ai", "4-weekly-numbers", "5-human-grading", "6-factory-line",
          "7-checking-yourself", "9-inbox-assistant", "notes", "system-map")


def run(folder, *arguments):
    done = subprocess.run([sys.executable, *arguments], cwd=ROOT / folder, stderr=subprocess.PIPE, text=True)
    print(done.stderr, end="", flush=True)
    return done


failed, total = [], 0
for name in SUITES:
    print(f"\n{name}", flush=True)
    if not (ROOT / name / "tests").is_dir():
        failed.append(f"{name} (no tests folder)")
        continue
    result = run(name, "-m", "unittest", "discover", "-s", "tests")
    count = int((re.search(r"^Ran (\d+) test", result.stderr, re.M) or [0, 0])[1])
    total += count
    if result.returncode or not count:
        failed.append(name)
if run("2-guardrails", "check_register.py").returncode:
    failed.append("control register")
print(f"\nFailed: {', '.join(failed)}" if failed else f"\nAll {total} tests passed.")
sys.exit(bool(failed))
