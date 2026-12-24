"""Run several AI agents on one job, each on its own copy, and check every one of them.

    python orchestrate.py check   plan.toml    is the plan safe to run?
    python orchestrate.py run     plan.toml    make the copies and start the agents, all at once
    python orchestrate.py verify  plan.toml    check each agent's work without asking the agent
    python orchestrate.py combine plan.toml    put the work that passed on one new branch, and check that

Run it from the project folder. It never touches your main branch and never pushes
anything. You decide what happens to the combined branch.

The agents, and the checks you list in the plan, run as you, with your access. The
separate copies stop agents from overwriting each other. They are not a sandbox.
"""
import argparse
import concurrent.futures
import json
import re
import subprocess
import sys
import tomllib
from pathlib import Path

NAME = re.compile(r"[a-z0-9]+(-[a-z0-9]+)*")


class Stop(Exception):
    """Something a person has to fix before going on."""


def git(folder, *arguments):
    done = subprocess.run(["git", "-C", str(folder), *arguments], capture_output=True, text=True, encoding="utf-8")
    if done.returncode:
        raise Stop(f"git {arguments[0]} failed in {folder}: {done.stderr.strip() or done.stdout.strip()}")
    return done.stdout


def parts(path):
    """A path as comparable pieces. Letter case is ignored, because Windows and Macs ignore it."""
    return tuple(piece for piece in path.replace("\\", "/").casefold().split("/") if piece not in ("", "."))


def covers(owned, path):
    """True if the owned file or folder is the path, or contains it."""
    owned, path = parts(owned), parts(path)
    return path[: len(owned)] == owned


def plan_problems(plan):
    problems, seen = [], set()
    lanes = plan.get("lane") or []
    if not NAME.fullmatch(str(plan.get("name", ""))):
        problems.append("the plan needs a name made of small letters, digits and dashes")
    for field in ("agent", "checks"):
        value = plan.get(field)
        if not isinstance(value, list) or not value:
            problems.append(f"the plan needs '{field}'")
    if not all(isinstance(c, list) and c for c in plan.get("checks") or []):
        problems.append("each check must be a list, like [\"npm\", \"test\"]")
    if len(lanes) < 2:
        problems.append("one lane isn't a wave: just do the work")
    for lane in lanes:
        name = str(lane.get("id", ""))
        if not NAME.fullmatch(name) or name == "combined":
            problems.append(f"'{name}' can't be a lane id")
        if name in seen:
            problems.append(f"{name}: listed twice")
        seen.add(name)
        if not lane.get("task"):
            problems.append(f"{name}: has no task")
        if not lane.get("owns"):
            problems.append(f"{name}: doesn't say which files it owns")
        for path in lane.get("owns") or []:
            if not parts(path) or ".." in parts(path) or ".git" in parts(path) or re.match(r"[/\\]|[A-Za-z]:", path):
                problems.append(f"{name}: can't own '{path}'")
            elif re.search(r"[*?\[]", path):
                problems.append(f"{name}: name a file or a folder, not a pattern ('{path}')")
    for i, one in enumerate(lanes):
        for other in lanes[i + 1:]:
            for a in one.get("owns") or []:
                for b in other.get("owns") or []:
                    if covers(a, b) or covers(b, a):
                        problems.append(f"{one.get('id')} and {other.get('id')} both own '{a if covers(b, a) else b}'")
    return problems


def load(path):
    plan = tomllib.loads(Path(path).read_text(encoding="utf-8"))
    problems = plan_problems(plan)
    if problems:
        raise Stop("This plan isn't safe to run:\n" + "\n".join(f"  - {p}" for p in problems))
    return plan


class Wave:
    def __init__(self, plan, project):
        self.plan, self.lanes = plan, plan["lane"]
        self.project = Path(git(project, "rev-parse", "--show-toplevel").strip())
        self.home = self.project.parent / f"{self.project.name}-wave-{plan['name']}"
        self.record = self.home / "wave.json"

    def folder(self, lane):
        return self.home / lane["id"]

    def base(self):
        if not self.record.is_file():
            raise Stop("This wave hasn't been started. Use 'run' first.")
        return json.loads(self.record.read_text(encoding="utf-8"))["base"]

    def copy(self, name, base):
        git(self.project, "worktree", "add", "-q", "-b", self.branch(name), str(self.home / name), base)

    def branch(self, name):
        return f"wave/{self.plan['name']}/{name}"

    # ---- run
    def run(self):
        if self.home.exists():
            raise Stop(f"{self.home} already exists. Look at what's in it, then remove it or rename the wave.")
        # Every lane starts from one fixed point, even if the main branch moves meanwhile.
        base = git(self.project, "rev-parse", f"{self.plan.get('base', 'main')}^{{commit}}").strip()
        self.home.mkdir()
        self.record.write_text(json.dumps({"base": base}), encoding="utf-8")
        for lane in self.lanes:
            self.copy(lane["id"], base)
        with concurrent.futures.ThreadPoolExecutor(len(self.lanes)) as pool:
            return dict(zip((lane["id"] for lane in self.lanes), pool.map(self.start_agent, self.lanes)))

    def start_agent(self, lane):
        task = (
            f"{lane['task'].strip()}\n\nWork only in this folder. Change only: {', '.join(lane['owns'])}. "
            "Other agents are changing the rest right now. If the task can't be done inside those files, "
            "stop and say why. Don't commit: that happens after you finish."
        )
        log = self.home / f"{lane['id']}.log"
        try:
            with log.open("wb") as out:
                done = subprocess.run([*self.plan["agent"], task], cwd=self.folder(lane), stdin=subprocess.DEVNULL, stdout=out,
                                      stderr=subprocess.STDOUT, timeout=60 * self.plan.get("timeout_minutes", 60))
            return "finished" if done.returncode == 0 else f"stopped with code {done.returncode}, see {log.name}"
        except subprocess.TimeoutExpired:
            return "ran out of time"
        except OSError as error:
            return f"couldn't start: {error}"

    # ---- verify
    def changed(self, folder, base):
        """Every file that differs from the starting point, saved or not, including both ends of a rename."""
        git(folder, "add", "--all")
        return [p for p in git(folder, "diff", "--cached", "--name-only", "--no-renames", "-z", base).split("\0") if p]

    def run_checks(self, folder):
        for check in self.plan["checks"]:
            try:
                done = subprocess.run(check, cwd=folder, stdin=subprocess.DEVNULL, capture_output=True, text=True, encoding="utf-8",
                                      errors="replace", timeout=60 * self.plan.get("timeout_minutes", 60))
            except subprocess.TimeoutExpired:
                return f"'{' '.join(check)}' ran out of time"
            except OSError as error:
                return f"'{' '.join(check)}' couldn't start: {error}"
            if done.returncode:
                last = (done.stdout + done.stderr).strip().splitlines()[-1:] or ["no output"]
                return f"'{' '.join(check)}' failed: {last[0]}"
        return None

    def verify_lane(self, lane, base):
        """Return (the reason this lane fails or None, the exact version that was checked).

        The agent's own report is never read.
        """
        folder = self.folder(lane)
        if git(folder, "rev-parse", "--symbolic-full-name", "HEAD").strip() != f"refs/heads/{self.branch(lane['id'])}":
            return "it left its own branch", None
        files = self.changed(folder, base)
        if not files:
            return "changed nothing", None
        outside = [f for f in files if not any(covers(o, f) for o in lane["owns"])]
        if outside:
            return f"changed files it doesn't own: {', '.join(outside[:5])}", None
        if git(folder, "status", "--porcelain"):
            git(folder, "commit", "-q", "-m", f"wave {self.plan['name']}: {lane['id']}")
        version = git(folder, "rev-parse", "HEAD").strip()
        return self.check_version(lane["id"], version), version

    def check_version(self, name, version):
        """Run the checks on a clean copy of one version, so that nothing left lying around can help it pass."""
        clean = self.home / f"checking-{name}"
        git(self.project, "worktree", "add", "-q", "--detach", str(clean), version)
        try:
            return self.run_checks(clean)
        finally:
            git(self.project, "worktree", "remove", "--force", str(clean))

    def verify(self):
        base = self.base()
        return {lane["id"]: self.verify_lane(lane, base) for lane in self.lanes}

    def reasons(self):
        return {name: reason for name, (reason, _) in self.verify().items()}

    # ---- combine
    def combine(self):
        results = self.verify()
        failed = {name: reason for name, (reason, _) in results.items() if reason}
        if failed:
            raise Stop("Not combined, because these lanes failed:\n" + "\n".join(f"  - {k}: {v}" for k, v in failed.items()))
        if (self.home / "combined").exists():
            raise Stop("There's already a combined copy. Remove it to combine again.")
        self.copy("combined", self.base())
        folder = self.home / "combined"
        for lane in self.lanes:
            # Merge the version that was checked, not whatever the branch says by now.
            git(folder, "merge", "-q", "--no-ff", "-m", f"wave {self.plan['name']}: add {lane['id']}", results[lane["id"]][1])
        failed = self.check_version("combined", git(folder, "rev-parse", "HEAD").strip())
        if failed:
            raise Stop(f"Each lane passed alone, but not together: {failed}")
        return self.branch("combined")


def main(argv=None):
    parser = argparse.ArgumentParser(description="Run several AI agents on one job and check every one.")
    parser.add_argument("step", choices=("check", "run", "verify", "combine"))
    parser.add_argument("plan", type=Path)
    options = parser.parse_args(argv)
    try:
        wave = Wave(load(options.plan), Path.cwd())
        if options.step == "check":
            print(f"{len(wave.lanes)} lanes, no shared files. Safe to run.")
        elif options.step == "run":
            for lane, result in wave.run().items():
                print(f"{lane:20} {result}")
            print("\nFinished isn't the same as correct. Next: verify.")
        elif options.step == "verify":
            results = wave.reasons()
            for lane, reason in results.items():
                print(f"{'FAIL' if reason else 'PASS'}  {lane:20} {reason or ''}".rstrip())
            return int(any(results.values()))
        else:
            print(f"Every lane passed, alone and together. Review this branch: {wave.combine()}")
    except (Stop, tomllib.TOMLDecodeError, OSError) as problem:
        print(problem, file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
