"""Refuse three ways of sending work that hide a problem.

Claude Code hook: PreToolUse, on typed commands.

  - a forced push, which can erase someone else's work
  - a push that skips the checks
  - a push piped into another command, which hides whether it worked

Like the production check, this is a seat belt. It reads the command as text, so a
disguised one gets through. The real lock belongs in GitHub: protect the main copy.
It fails open for that reason.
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
BREAKS = {"&&", "||", ";", "&", "|", "|&", "\n", "(", ")"}


def words(command):
    command = re.sub(r"\\\r?\n|\d*>&\d+|&>>?", " ", command)  # joined lines, and where output is sent
    reader = shlex.shlex(command.replace("\n", " ; "), posix=True, punctuation_chars="();&|")
    reader.whitespace_split = True
    reader.commenters = ""
    return list(reader)


def git_pushes(command):
    """Yield (arguments after 'push', the symbol that ends the command) for each git push."""
    piece = []
    for word in [*words(command), ";"]:
        if word not in BREAKS:
            piece.append(word)
            continue
        names = [w.replace("\\", "/").rsplit("/", 1)[-1].lower().removesuffix(".exe") for w in piece]
        if "git" in names:
            rest = piece[names.index("git") + 1:]
            while rest and rest[0].startswith("-"):
                rest = rest[2:] if rest[0] in TAKES_A_VALUE else rest[1:]
            if rest and rest[0] == "push":
                yield rest[1:], word
        piece = []


def judge(command):
    for arguments, ending in git_pushes(command):
        skip = False
        for word in arguments:
            if skip:
                skip = False
                continue
            skip = word in TAKES_A_VALUE
            short = word[1:] if re.fullmatch(r"-[a-zA-Z]+", word) else ""
            if word.startswith("--force") or word == "--mirror" or "f" in short or (word.startswith("+") and len(word) > 1):
                return "A forced push can erase someone else's work. Bring the latest version in, then push normally."
            if word == "--no-verify":
                return "Don't skip the checks. If one is wrong, fix the check or ask a person."
        if ending in ("|", "|&"):
            return "Don't pipe a push into another command. That hides whether it worked. Run it alone."
    return None


def main():
    try:
        refusal = judge(str((json.load(sys.stdin).get("tool_input") or {}).get("command") or ""))
    except Exception:
        return 0  # fail open: see the note at the top
    if refusal:
        note("stopped", "safe-push")
        json.dump(
            {
                "hookSpecificOutput": {
                    "hookEventName": "PreToolUse",
                    "permissionDecision": "deny",
                    "permissionDecisionReason": refusal,
                }
            },
            sys.stdout,
        )
    return 0


if __name__ == "__main__":
    sys.exit(main())
