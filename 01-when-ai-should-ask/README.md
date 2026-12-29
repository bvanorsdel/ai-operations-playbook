# When should an AI ask a person?

**For:** any team that is starting to hand work to AI. No code needed.

## The problem

I run several AI work sessions at once, often from my phone. Each one stopped to ask me questions. Some of those questions mattered. Many were the AI asking permission to do what it had already recommended, and the work sat still until I answered.

## What I decided, and why

I counted before I changed anything. In September 2026 the records showed that, in review sessions, I had accepted the AI's recommendation 434 times out of 475 (91%). A wider recount in December gave 775 of 871 (89%) for the same period. For those questions I was mostly a delay.

One kind of question was different. When it let me pick several options at once, I took the AI's suggestion less than half the time (12 of 28, so a small sample). My judgment seemed to be adding something there.

So I split the decisions:

- The AI acts on its own recommendation, and logs it in one plain sentence, for kinds of decision I've handed to it. Those are ones where a mistake would be cheap to undo.
- It always asks about [seven kinds of question](decision-rights-template.md#2-what-the-ai-always-asks-about), including money, live systems and anything hard to reverse.
- A short list is never the AI's to decide, whatever anyone says in the conversation.

## How it works

| File | Use it to |
|---|---|
| [Decision rights template](decision-rights-template.md) | Agree the split for one process, in one meeting |
| [Question format](question-format.md) | Get questions you can answer on the first read |
| [Five-line report](end-of-work-report.md) | Know what needs you without reading everything |
| [Report checker](../02-guardrails/hooks/check_report.py) | Send back a report that's out of shape or doesn't say who acts. This one is a script, for Claude Code |
| [Hand-off note](handoff-note-template.md) | Pass work to the next session, or the next person |
| [Claude skill](skill/decision-rights/SKILL.md) | Have Claude follow all of the above |

Two filled-in examples: [expense review](examples/finance-expense-review.md) and [new-hire setup](examples/hr-new-hire-setup.md).

To use the skill, copy the `decision-rights` folder into `.claude/skills/` in your project, and put your completed template beside your work as `decision-rights.md`.

## What it changed

In review sessions, decisions that are cheap to undo no longer wait for me, and each one is logged where I can read it.

It did not make the AI ask less often overall. When I recounted in December, review sessions averaged 0.77 questions each, up from 0.69 before the change. I had added other rules in the meantime, including one that says every open decision must be asked properly instead of being buried in a paragraph. I can't separate the effects.

The five-line report didn't hold up as a written rule either. From November 30 to December 24, 2026, our own checker sent back 209 questions and reports, mostly for not saying who acts.

## What I'd do differently

I'd measure the result as carefully as I measured the problem. I counted for three months before the change and then didn't look again until December. I also never recorded how long work sat waiting afterward, and that was the number I cared about.
