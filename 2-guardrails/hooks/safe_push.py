"""Refuse three ways of sending work that hide a problem.

Claude Code hook: PreToolUse, on typed commands.

  - a forced push, which can erase someone else's work (--force-with-lease is safer,
    but it can still erase, so it's refused too)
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
# Git accepts a long option cut short, such as --forc.
FORCED = ("--force", "--force-with-lease", "--force-if-includes")
SKIPPED = ("--no-verify",)
# Words that can come before the real command.
LEADS = {"sudo", "env", "command", "exec", "time", "nohup"}
# Text handed to another program, up to its closing word. It isn't a command.
HANDED_OVER = re.compile(r"(<<-?\s*(['\"]?)(\w+)\2[^\n]*)\n.*?^\s*\3\s*$", re.S | re.M)
BREAKS = {"&&", "||", ";", "&", "|", "|&", "\n", "(", ")"}


def without_comments(command):
    """Drop each comment: from an unquoted # at the start of a word to the end of its line."""
    kept, quote, skipping, i = [], "", False, 0
    while i < len(command):
        letter = command[i]
        if skipping:
            skipping = letter != "\n"
            i += skipping
            continue
        if letter == "\\" and quote != "'":
            kept.append(command[i:i + 2])
            i += 2
            continue
        if quote:
            quote = "" if letter == quote else quote
        elif letter in "'\"":
            quote = letter
        elif letter == "#" and (not kept or kept[-1][-1] in " \t\n;&|()"):
            skipping = True
            continue
        kept.append(letter)
        i += 1
    return "".join(kept)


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
        if word not in BREAKS:
            piece.append(word)
            continue
        while piece and (piece[0] in LEADS or re.fullmatch(r"\w+=.*", piece[0], re.S)):
            piece = piece[1:]
        if piece and piece[0].replace("\\", "/").rsplit("/", 1)[-1].lower() in ("git", "git.exe"):
            if word == ")" and place + 1 < len(every):
                word = every[place + 1]  # (git push) | tail
            rest = piece[1:]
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
        pushes = list(git_pushes(without_comments(HANDED_OVER.sub(r"\1", command))))
    except ValueError:  # quotes that don't match up
        if re.search(r"\bgit\b.*\bpush\b", HANDED_OVER.sub("", command), re.S):
            return "This push can't be read, because its quotes don't match up. Run it alone, without them."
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
