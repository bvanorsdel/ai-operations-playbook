"""Refuse three ways of sending work that hide a problem.

Claude Code hooks: PreToolUse, on typed commands, and PreSkillShellCommand, for commands
a skill runs while it loads.

  - a forced push, which can erase someone else's work (--force-with-lease is safer,
    but it can still erase, so it's refused too)
  - a push that skips the checks
  - a push piped into another command, which hides whether it worked

It reads the command as text and keeps that simple on purpose. When it can't tell, it
refuses, so a comment or a note that mentions a forced push can set it off. A disguised
command still gets through. Like the production check, this is a seat belt. The real
lock belongs in GitHub: protect the main copy. If the hook itself breaks, work goes on.
"""
import json
import re
import shlex
import sys

try:
    from usage_log import note
except ImportError:  # copied without the log, which is fine
    def note(*_):
        pass

TAKES_A_VALUE = {"-C", "-c", "--git-dir", "--work-tree", "--namespace", "-o", "--push-option", "--repo", "--receive-pack", "--exec"}
# Git accepts a long option cut short, such as --forc.
FORCED = ("--force", "--force-with-lease", "--force-if-includes")
SKIPPED = ("--no-verify",)
# Commands that only handle text, so "git push" after one of them isn't a push.
ONLY_TEXT = {"echo", "printf", "grep", "rg", "write-output", "write-host", "select-string"}
BREAKS = {"&&", "||", ";", "&", "|", "|&", "(", ")"}


def words(command):
    command = re.sub(r"\\\r?\n|\d*>&\d+|&>>?", " ", command)  # joined lines, and where output is sent
    reader = shlex.shlex(command.replace("\n", " ; "), posix=True, punctuation_chars="();&|")
    reader.whitespace_split = True
    reader.commenters = ""
    return list(reader)


def git_pushes(command):
    """Yield (arguments after 'push', the symbol that ends the command) for each git push."""
    piece, every = [], [*words(command), ";"]
    for place, word in enumerate(every):
        if word not in BREAKS and not (word and set(word) <= set("();&|")):
            piece.append(word)
            continue
        while piece and re.fullmatch(r"\w+=.*", piece[0], re.S):  # settings that come before the command
            piece = piece[1:]
        names = [w.replace("\\", "/").rsplit("/", 1)[-1].lower().removesuffix(".exe") for w in piece]
        if names and names[0] not in ONLY_TEXT:
            if word.startswith(")") and place + 1 < len(every):
                word = every[place + 1]  # (git push) | tail
            for start in (i for i, name in enumerate(names) if name == "git"):
                rest = piece[start + 1:]
                while rest and rest[0].startswith("-"):
                    rest = rest[2:] if rest[0] in TAKES_A_VALUE else rest[1:]
                if rest and rest[0] == "push":
                    yield rest[1:], word
        piece = []


def short_for(word, options, least):
    name = word.split("=", 1)[0]
    return len(name) >= least and any(option.startswith(name) for option in options)


def judge(command):
    try:
        pushes = list(git_pushes(command))
    except ValueError:  # quotes that don't match up
        if re.search(r"\bgit\b.*\bpush\b", command, re.S):
            return "This command can't be read, because its quotes don't match up. Run the push alone."
        return None
    for arguments, ending in pushes:
        skip = False
        for word in arguments:
            if skip:
                skip = False
                continue
            skip = word in TAKES_A_VALUE
            short = word[1:] if re.fullmatch(r"-[a-zA-Z]+", word) else ""
            if short_for(word, FORCED, 4) or short_for(word, ("--mirror",), 3) or "f" in short or (word.startswith("+") and len(word) > 1):
                return "A forced push can erase someone else's work. Bring the latest version in, then push normally."
            if short_for(word, SKIPPED, 6):
                return "Don't skip the checks. If one is wrong, fix the check or ask a person."
        if ending in ("|", "|&"):
            return "Don't pipe a push into another command. That hides whether it worked. Run it alone."
    return None


def main():
    try:
        event = json.load(sys.stdin)
        refusal = judge(str((event.get("tool_input") or {}).get("command") or ""))
    except Exception:
        return 0  # fail open: see the note at the top
    if refusal:
        note("stopped", "safe-push")
        json.dump(
            {
                "hookSpecificOutput": {
                    "hookEventName": event.get("hook_event_name") or "PreToolUse",
                    "permissionDecision": "deny",
                    "permissionDecisionReason": refusal,
                }
            },
            sys.stdout,
        )
    return 0


if __name__ == "__main__":
    sys.exit(main())
