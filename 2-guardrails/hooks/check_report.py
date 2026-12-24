"""Send back an end-of-work report that is out of shape or doesn't say who acts.

Claude Code hook: Stop, which runs when the AI finishes a reply.

It checks the five-line report from example 1. A reply with no report in it is left
alone, because most replies aren't the end of the work.

It sends a reply back once. If the second try is still wrong, it lets it through:
a report with a flaw is better than a loop. It fails open for the same reason.
"""
import json
import re
import sys

try:
    from usage_log import note
except ImportError:  # copied without the log, which is fine
    def note(*_):
        pass

SHAPE = [
    ("1. [Name] decides:", re.compile(r"1\.\s+(?P<who>.+?) decides:")),
    ("2. [Name] does:", re.compile(r"2\.\s+(?P<who>.+?) does:")),
    ("3. The AI does next:", re.compile(r"3\.\s+(?P<who>.+?) does next:")),
    ("4. [Name] should know:", re.compile(r"4\.\s+(?P<who>.+?) should know:")),
    ("5. Finished:", re.compile(r"5\.\s+Finished:")),
]
# "I" and "you" mean different people to whoever reads the report later.
VAGUE = re.compile(r"(?<![\w/-])(I|I'm|I'll|I've|you|you'll|your|my)(?![\w/-])", re.I)


def problems(message):
    lines = [re.sub(r"[*`]", "", line).strip() for line in message.replace("\u2019", "'").strip().splitlines()]
    lines = [line for line in lines if line.strip("-_= ")]
    starts = [next((i for i, line in enumerate(lines) if pattern.match(line)), None) for _, pattern in SHAPE]
    if sum(start is not None for start in starts) < 3:
        return []  # not a report
    missing = [label for (label, _), start in zip(SHAPE, starts) if start is None]
    if missing:
        return [f"missing '{label}'" for label in missing]
    if starts != sorted(starts):
        return ["the five lines are out of order"]

    found = []
    ends = starts[1:] + [len(lines)]
    names = set()
    for number, ((label, pattern), start, end) in enumerate(zip(SHAPE, starts, ends), 1):
        head = pattern.match(lines[start])
        text = " ".join([lines[start][head.end():].strip(), *lines[start + 1:end]]).strip()
        if number in (1, 2, 4):
            names.add(head["who"])
        if not text:
            found.append(f"line {number} is empty. Write 'none'")
        vague = VAGUE.search(re.sub(r'"[^"]*"', "", lines[start] + " " + " ".join(lines[start + 1:end])))
        if vague:
            found.append(f"line {number} says '{vague[0]}'. Name the person or the AI")
    if len(names) > 1:
        found.append(f"lines 1, 2 and 4 name different people ({', '.join(sorted(names))})")
    verdict = lines[starts[4]].split(":", 1)[1].strip()
    if not re.match(r"(YES|NO)\b", verdict, re.I):
        found.append("line 5 must say YES or NO")
    elif verdict.upper().startswith("NO") and len(verdict.split()) < 3:
        found.append("line 5 says NO but not what it's waiting for")
    if ends[4] - starts[4] > 1:
        found.append("something comes after line 5. It has to be last")
    return found


def main():
    try:
        event = json.load(sys.stdin)
        if event.get("stop_hook_active"):
            return 0
        found = problems(event.get("last_assistant_message") or "")
    except Exception:
        return 0  # fail open: see the note at the top
    if found:
        note("stopped", "check-report")
        json.dump({"decision": "block", "reason": f"Fix the end-of-work report and send it again: {'; '.join(found)}."}, sys.stdout)
    return 0


if __name__ == "__main__":
    sys.exit(main())
