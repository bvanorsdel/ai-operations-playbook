"""Keep an AI agent from changing a live system without a person's approval.

Claude Code hooks: PreToolUse, on tools that can write to a database, and
PreSkillShellCommand, for commands a skill runs while it loads.

    practice system                  no opinion; normal permissions apply
    anything else, person present    ask the person
    anything else, nobody present    refuse

This covers the database servers listed in protect_production.json, and typed commands
that use a listed database program. On those, an unnamed target or an action this file
has never heard of is treated as live. It doesn't cover other ways to change a live
system, such as a deploy command.

The target is read from a named field in the tool call, never guessed from text.
A shell command that uses a listed database client therefore counts as "anything
else", even if it mentions the practice system. Practice work goes through the
database tool.

It does not catch a client missing from the list, a name disguised with quotes or
variables, or a script that connects by itself. On servers not listed in
protect_production.json, it reads only a field named "command".

This is a teaching version, written for this repo. It fails closed: if it cannot
read the call or its own settings, it blocks. Even so, treat it as a seat belt.
The real protection is that an unattended agent never holds a credential that can
write to the live system. See the README for what this check cannot do.
"""
import json
import os
import sys
from pathlib import Path

CONFIG = Path(os.environ.get("PROTECT_CONFIG") or Path(__file__).with_name("protect_production.json"))
SHELLS = {"Bash", "PowerShell"}
UNATTENDED_MODES = {"bypassPermissions", "dontAsk"}
LISTS = ("guarded_servers", "read_actions", "practice_actions", "practice_targets", "database_clients")


def no_repeats(pairs):
    if len({key for key, _ in pairs}) != len(pairs):
        raise ValueError("a setting is written twice")
    return dict(pairs)


def load_config(path):
    """Read the settings, refusing any mistake that would quietly weaken the check."""
    config = json.loads(path.read_text(encoding="utf-8"), object_pairs_hook=no_repeats)
    for name in LISTS:
        values = config[name]
        if not isinstance(values, list) or not values or not all(isinstance(v, str) and v and v == v.strip() for v in values):
            raise ValueError(f"{name} must be a list of names, with no spaces around them")
    if not isinstance(config["target_field"], str) or not config["target_field"]:
        raise ValueError("target_field must be a name")
    if set(config["read_actions"]) & set(config["practice_actions"]):
        raise ValueError("an action cannot be both a read and a practice action")
    return config


def unattended(event, env):
    return event.get("permission_mode") in UNATTENDED_MODES or env.get("AGENT_UNATTENDED") == "1"


def risky_target(event, config):
    """Describe the target if this call may change a live system, else None."""
    tool = event["tool_name"]
    request = event.get("tool_input") or {}
    if tool in SHELLS and not (isinstance(request, dict) and isinstance(request.get("command"), str) and request["command"].strip()):
        raise ValueError("a typed command with no command in it")

    # Tools from connected servers are named mcp__<server>__<action>.
    prefixes = [f"mcp__{server}__" for server in config["guarded_servers"]]
    prefix = next((p for p in prefixes if tool.startswith(p)), None)
    if prefix is None:
        # Any tool that runs a typed command, whatever it is called. A typed command
        # can name one system in a comment and connect to another, so no wording in it
        # proves that it is safe.
        command = str(request.get("command") or "").lower()
        client = next((name for name in config["database_clients"] if name.lower() in command), None)
        return f"a database this check cannot identify (the command uses {client})" if client else None

    action = tool[len(prefix):]
    if action in config["read_actions"]:
        return None
    # Only a listed action is known to act on the system its target field names.
    if action not in config["practice_actions"]:
        return f"a live system (it does not know what '{action}' acts on)"
    target = request.get(config["target_field"])
    if target in config["practice_targets"]:
        return None
    return f"'{target}', which is not a practice system" if target else "a system it does not name"


def judge(event, config, env):
    """Return (decision, reason), or None for no opinion."""
    target = risky_target(event, config)
    if target is None:
        return None
    if unattended(event, env):
        return "deny", f"This could change {target}, and nobody is here to approve it. Stop and leave it for a person."
    return "ask", f"This could change {target}. Approve only if you expected this exact change."


def main():
    try:
        config = load_config(CONFIG)
        event = json.load(sys.stdin)
        verdict = judge(event, config, os.environ)
    except Exception as error:
        print(f"protect_production could not judge this call ({type(error).__name__}), so it is blocked.", file=sys.stderr)
        return 2  # fail closed
    if verdict:
        decision, reason = verdict
        when = event.get("hook_event_name") or "PreToolUse"
        if when != "PreToolUse":  # nobody can be asked while a skill is loading
            decision, reason = "deny", f"{reason} A skill tried this while it was loading."
        json.dump(
            {
                "hookSpecificOutput": {
                    "hookEventName": when,
                    "permissionDecision": decision,
                    "permissionDecisionReason": reason,
                }
            },
            sys.stdout,
        )
    return 0


if __name__ == "__main__":
    sys.exit(main())
