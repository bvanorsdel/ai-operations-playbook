"""Refuse to start a helper agent unless the request names a model.

Claude Code hook: PreToolUse, on the tool that starts helper agents.

A helper that names no model, or one not listed below, quietly takes a default, which may be the most
expensive model you have. This check makes the choice deliberate, and asks for a
written reason before the premium model is used.

It controls cost. It is not a security boundary, so it fails open: if the input
cannot be read, the call goes ahead as if this check were not here.
"""
import json
import re
import sys

try:
    from usage_log import note
except ImportError:  # copied without the log, which is fine
    def note(*_):
        pass

# Edit these to match your own models and your own idea of what each is for.
ROUTING = {
    "haiku": "short, repetitive lookups",
    "sonnet": "finding files, reading, summarizing",
    "opus": "writing, checking, tests, most real work",
    "fable": "design or security judgment",
}
PREMIUM = {"fable"}

# Helper types that already have a model fixed elsewhere. A "fork" always runs on
# its parent's model.
EXEMPT_TYPES = {"fork", "statusline-setup", "claude-code-guide"}

REASON = re.compile(r"^\s*reason:\s*\w+\W+\w+", re.I)


def judge(event):
    """Return the reason to refuse the call, or None to let it through."""
    request = event.get("tool_input") or {}
    if request.get("subagent_type") in EXEMPT_TYPES:
        return None

    model = request.get("model")
    model = model.strip().lower() if isinstance(model, str) else ""
    if not any(name in model for name in ROUTING):
        choices = "; ".join(f"{name}: {use}" for name, use in ROUTING.items())
        return f"Name a model for this helper, then call again. {choices}."

    if any(name in model for name in PREMIUM):
        if not REASON.match(str(request.get("description") or "")):
            return (
                f"{model} is the premium model. Begin the description with "
                "'reason: ' and say why this needs it, or use a cheaper model."
            )
    return None


def main():
    try:
        refusal = judge(json.load(sys.stdin))
    except Exception:
        return 0  # fail open: see the note at the top
    if refusal:
        note("stopped", "require-model")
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
