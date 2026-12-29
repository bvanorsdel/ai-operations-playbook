# What an AI should remember

An AI session starts out knowing nothing about yesterday. Whatever carries over has to be written down, and somebody has to decide what gets loaded every time and what stays on the shelf.

## Longer instructions stopped working

My main instruction file grew every time something went wrong, until it reached 40,858 bytes. One of the tools reading it stopped at 32,768. It gave no warning, so for that tool the last part of my rules had simply gone missing.

What I changed:

- The file has a hard limit, and an automatic check refuses a version that goes over it. Today it's about 25,000 bytes.
- The rules that prevent real harm come first, in case anything does get cut.
- To add a rule at the limit, you have to remove or move one.
- A rule belongs in the main file only if it applies to every task. The rest sit in files that are opened when needed.

I did the same with the longest procedure the AI follows. It went from 293,260 bytes to 30,406, and the detail moved to 23 files that are read only when a step calls for them.

## How the notes are organized

| Layer | What it holds | When it loads |
|---|---|---|
| Index | One line per topic, with a pointer | Every session |
| Live board | What is open now, and what would close it | The top, every session |
| Topic lists | Lasting notes on one subject | When the subject comes up |
| Single notes | One fact, why it matters, how to use it | When an index points to it |

Each note holds one fact and the reason for it. The reason is what lets the AI, or a new employee, handle a case the rule didn't foresee.

The live board is the part that gets out of date fastest. Ours once grew to 327 lines, and most of the 30 lines a session sees were finished work. [`show_board.py`](../02-guardrails/hooks/show_board.py) shows only the top, so finished items have to leave. [`instruction_size.py`](../02-guardrails/checks/instruction_size.py) does the same job for the instruction file.

## The most useful kind of note

It says "this is finished, don't do it again". An AI that comes across something that looks half done will try to be helpful and finish it. That's a problem if the thing was an email to 250 people.

The [hand-off template](../01-when-ai-should-ask/handoff-note-template.md) has a line for it.
