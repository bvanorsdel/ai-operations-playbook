# Guardrails that don't depend on memory

**For:** teams using Claude Code or another AI agent that can act on real systems.

## The problem

I had written good rules, and the AI followed them when it remembered. Two examples:

- Helper agents were supposed to say which AI model they needed. They usually didn't, so they quietly ran on the default, which was often the most expensive one.
- The file of notes that loads into every session had a size limit. It was broken five times in one month. Past a certain size, the end of the file gets cut off without a warning.

## What I decided, and why

If breaking a rule costs real money or can't be undone, a script should enforce it. Everything else can stay a written rule.

I also decided that every check needs a reason to exist and a condition for removing it. Checks slow things down, and without an exit they pile up until people work around them.

## How it works

Claude Code can run a small script before or after the AI takes an action. The script can allow the action, refuse it, or ask a person.

| Check | What it does | If the check itself breaks |
|---|---|---|
| [`require_model.py`](hooks/require_model.py) | Refuses to start a helper that doesn't name a model. The premium model also needs a written reason. | Work continues. It only controls cost. |
| [`protect_production.py`](hooks/protect_production.py) | Leaves the practice system alone. For anything else, including a target it doesn't recognize or a database command typed into a shell, it asks a person, or refuses if nobody is there. | The action is blocked. |
| [`memory_budget.py`](hooks/memory_budget.py) | Tells the AI to trim a notes file that has grown past its limit. | Work continues. |

That last column is a decision somebody should make on purpose for every check. A cost control that breaks shouldn't stop the business. A safety control that breaks should.

The [control register](control-register.toml) lists each check with its owner, its test, the reason for it, and when to retire it. [`check_register.py`](check_register.py) fails if your settings run a check that nobody registered, or one it can't read. It understands Python scripts in your project's `.claude` folder.

### Try it

1. Copy `hooks/` into `.claude/hooks/` in your project.
2. Merge [`settings.example.json`](settings.example.json) into `.claude/settings.json`. On Windows, use `python` if `python3` isn't found.
3. Put your own servers, system names and actions in `protect_production.json`. It judges only the servers you list there.
4. Add your own checks to the register, then run `python check_register.py --settings path/to/.claude/settings.json`.

The `onFailure` setting on the production check blocks the action if the check crashes or times out. It needs Claude Code 2.1.295 or later.

### What the production check cannot do

It's a seat belt. It catches an honest mistake. It won't catch a disguised command, a database program or connection missing from its list, or a script that connects to the live system by itself. [One of the tests](tests/test_protect_production.py) shows each of these getting through. It can also stop something harmless, such as reading a file with `psql` in its name. Claude Code's documentation makes the same point about [matching command text](https://code.claude.com/docs/en/permissions). The real protection is making sure an unattended agent never holds a password that can change the live system.

This version was written to explain the idea. It isn't the one I run.

## What it changed

| Period in 2026 | Helper agents that named a model |
|---|---|
| No rule (June 9 to September 8) | 134 of 1,309 (10%) |
| Written rule (September 9 to November 29) | 600 of 2,260 (27%) |
| Script (December 1 to 23) | 1,339 of 1,348 (99%) |

The script refused the last nine, so no helper started without a named model.

The memory check has sent 84 oversized edits back for trimming since November.

## What I'd do differently

I'd write the check first. The rule about naming a model sat in my notes for nearly three months before a short script enforced it.

I'd also let a new check watch for a while before it blocks anything. I did that with one that looks for database queries with no row limit. Its early catches were false alarms, so it still only watches. If I'd switched it on right away, it would have blocked good work.
