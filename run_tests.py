"""Run every example's tests, then check that the control register is complete."""
import re
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
# Named one by one, so that a suite that goes missing is a failure.
SUITES = ("02-guardrails", "03-ai-reviewing-ai", "04-weekly-numbers", "05-human-grading", "06-factory-line",
          "07-checking-yourself", "09-inbox-assistant", "11-shared-board", "12-reading-list", "14-watch-score-act", "15-process-worksheet", "16-workshop-kit",
          "notes", "system-map")


def run(folder, *arguments):
    done = subprocess.run([sys.executable, *arguments], cwd=ROOT / folder, stderr=subprocess.PIPE, text=True)
    print(done.stderr, end="", flush=True)
    return done


failed, total, skipped = [], 0, 0
for name in SUITES:
    print(f"\n{name}", flush=True)
    if not (ROOT / name / "tests").is_dir():
        failed.append(f"{name} (no tests folder)")
        continue
    result = run(name, "-m", "unittest", "discover", "-s", "tests")
    count = int((re.search(r"^Ran (\d+) test", result.stderr, re.M) or [0, 0])[1])
    total += count
    skipped += int((re.search(r"skipped=(\d+)", result.stderr) or [0, 0])[1])
    if result.returncode or not count:
        failed.append(name)
if run("02-guardrails", "check_register.py").returncode:
    failed.append("control register")
why = "they need Node, and it isn't installed" if not shutil.which("node") else "run that suite with -v to see why"
passed = f"All {total} tests passed." if not skipped else f"{total - skipped} tests passed. {skipped} were skipped: {why}."
print(f"\nFailed: {', '.join(failed)}" if failed else f"\n{passed}")
sys.exit(bool(failed))
