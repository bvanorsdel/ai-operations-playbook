"""Show every open change in one table, with the order to merge them in.

    python queue_plan.py                              read this project's open pull requests, using GitHub's gh tool
    python queue_plan.py --file sample/queue.json     read a saved list

It only reads. It never merges, comments or changes anything.
"""
import argparse
import json
import re
import subprocess
import sys

import change_risk

FIELDS = "number,title,body,isDraft,mergeable,mergeStateStatus,baseRefName,files,changedFiles,additions,deletions,statusCheckRollup,reviewDecision"
LINK = r"(?:PR\s*)?(?:#|https://github\.com/[\w.-]+/[\w.-]+/pull/)(\d+)"
NEEDS = re.compile(rf"\b(?:depends on|blocked by)\W{{0,6}}({LINK}(?:(?:\s|,|and)+{LINK})*)", re.I)
GOOD = {"SUCCESS", "NEUTRAL", "SKIPPED"}
WAITING = {"", "PENDING", "QUEUED", "IN_PROGRESS", "EXPECTED", "WAITING", "REQUESTED"}


def check_state(change):
    """green, running, failing or none. A check that hasn't reported is never counted as green."""
    results = []
    for check in change.get("statusCheckRollup") or []:
        results.append(str(check.get("conclusion") or check.get("state") or check.get("status") or "").upper())
    if not results:
        return "none"
    if any(r not in GOOD and r not in WAITING for r in results):
        return "failing"
    return "running" if any(r in WAITING for r in results) else "green"


def files_of(change):
    """The files a change touches, or nothing if that can't be known. Nothing is rated high risk."""
    listed = change.get("files") or []
    # GitHub's list leaves out a renamed file's old name, so a file moved out of a risky folder would look safe.
    if any(f.get("changeType") not in ("ADDED", "MODIFIED", "DELETED", "CHANGED") for f in listed):
        return []
    names = [f["path"] for f in listed]
    # A long list can arrive cut short. Judging half a change would be worse than not judging it.
    return names if len(names) == change.get("changedFiles", len(names)) else []


def needs(change):
    return {int(n) for found in NEEDS.finditer(change.get("body") or "") for n in re.findall(LINK, found[1], re.I)}


def state_of(change, main="main"):
    if change.get("isDraft"):
        return "draft"
    if change.get("mergeable") == "CONFLICTING":
        return "conflict"
    checks = check_state(change)
    if checks != "green":
        return {"none": "no checks ran", "running": "checks running", "failing": "checks failing"}[checks]
    if change.get("reviewDecision") == "CHANGES_REQUESTED":
        return "changes asked for"
    if change.get("reviewDecision") == "REVIEW_REQUIRED":
        return "needs a review"
    if change.get("baseRefName") != main:
        return "not for main"
    # GitHub's own verdict covers rules this script can't see. Being behind is fine: that's fixed at its turn.
    if change.get("mergeStateStatus") == "BLOCKED":
        return "blocked by a rule"
    fine = change.get("mergeable") == "MERGEABLE" and change.get("mergeStateStatus") in ("CLEAN", "BEHIND", "HAS_HOOKS", "UNSTABLE")
    return "ready" if fine else "not known yet"


def plan(changes, rules, complete=True, main="main"):
    """Return one row per change, in merge order, then the ones that can't go yet.

    If the list is complete, a change that isn't on it is no longer open. If it was cut
    short, nobody knows, so anything that depends on a missing change has to wait.
    """
    rows, listed = {}, {c["number"] for c in changes}
    for change in changes:
        files = files_of(change)
        level, why = change_risk.rate(files, rules)
        rows[change["number"]] = {
            "number": change["number"], "title": change["title"], "state": state_of(change, main), "risk": level, "why": why,
            "files": {f.casefold() for f in files}, "size": change.get("additions", 0) + change.get("deletions", 0),
            "waits_for": sorted((needs(change) & listed if complete else needs(change)) - {change["number"]}),
        }
    order, left = [], [r for r in rows.values() if r["state"] == "ready"]
    while left:
        done = {r["number"] for r in order}
        free = [r for r in left if set(r["waits_for"]) <= done]
        if not free:
            break
        # Changes that share files with others go later, because each one forces the rest to be checked
        # again. Then small ones first: they clear quickly.
        shared = lambda r: sum(bool(r["files"] & o["files"]) for o in left if o is not r)
        order.append(min(free, key=lambda r: (shared(r), r["size"], r["number"])))
        left.remove(order[-1])
    for place, row in enumerate(order, 1):
        row["order"] = place
    return order + sorted((r for r in rows.values() if "order" not in r), key=lambda r: r["number"])


def table(rows):
    lines = [f"{'Order':<6}{'Change':<8}{'State':<18}{'Risk':<8}{'Who says yes':<20}Title"]
    for r in rows:
        waiting = [f"#{n}" for n in r["waits_for"]]
        state = f"waits for {', '.join(waiting)}" if waiting and "order" not in r and r["state"] == "ready" else r["state"]
        who = "a person, each time" if r["risk"] == "high" else "the run's approval"
        lines.append(f"{r.get('order', '-'):<6}{'#' + str(r['number']):<8}{state:<18}{r['risk']:<8}{who:<20}{r['title']}")
    lines += ["", *(f"#{r['number']} is high risk: {', '.join(r['why'])}" for r in rows if r["risk"] == "high")]
    return "\n".join(lines).rstrip()


def main(argv=None):
    parser = argparse.ArgumentParser(description="Plan the order for merging open changes.")
    parser.add_argument("--file", help="a saved list, instead of asking GitHub")
    options = parser.parse_args(argv)
    complete, trunk = True, "main"
    if options.file:
        with open(options.file, encoding="utf-8") as saved:
            changes = json.load(saved)
    else:
        done = subprocess.run(["gh", "pr", "list", "--state", "open", "--limit", "100", "--json", FIELDS], capture_output=True, text=True, encoding="utf-8")
        if done.returncode:
            print(done.stderr.strip() or "gh couldn't list the pull requests", file=sys.stderr)
            return 1
        changes = json.loads(done.stdout)
        trunk = subprocess.run(["gh", "repo", "view", "--json", "defaultBranchRef", "--jq", ".defaultBranchRef.name"], capture_output=True, text=True, encoding="utf-8").stdout.strip()
        if len(changes) == 100:
            complete = False
            print("There may be more than 100 open changes. Only 100 were read.", file=sys.stderr)
    print(table(plan(changes, change_risk.load(), complete, trunk)) if changes else "Nothing is waiting.")
    return 0


if __name__ == "__main__":
    for stream in (sys.stdout, sys.stderr):
        stream.reconfigure(encoding="utf-8", errors="replace")  # Windows can't print every symbol otherwise
    sys.exit(main())
