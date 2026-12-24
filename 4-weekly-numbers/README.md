# The weekly numbers page

**For:** sales, marketing and operations leaders who get their numbers from several places.

## The problem

My marketing results were spread across an email tool, a web analytics tool and the product's own database. Pulling them together by hand is dull, so it gets skipped. And once you've put work into a channel, it's easy to find a reason to give it one more week.

## What I decided, and why

- **Agree the stop rules before the results come in.** Mine was six weeks of real effort with no sign-ups at all. (One sign-up, ever, is enough to say "keep", so a channel that worked once and then went quiet still needs a person to notice.) It's much easier to agree to that in week one than in week six.
- **Let the AI gather, and let a script judge.** An AI is good at collecting numbers from different tools. The verdict should come out the same way every week, so a fixed script does the arithmetic and applies the rules.
- **Count each sign-up once.** If two channels both claim the same person, agree beforehand which one gets it. The script adds the channels up, and it can't see a double count.
- **A person makes the call.** The page recommends. It never changes a campaign.
- **Never fill a gap with a guess.** A number nobody could read says "not read". It doesn't become a zero. Without the sign-up count there's no verdict, unless someone complained, which always says "pause". If complaints weren't read, the verdict says so.
- **Counts only.** The script refuses a file containing an email address, a number of 12 or more digits, or an unbroken run of 12 or more letters and digits with at least one digit, which is what many account numbers look like. It can't recognize a name, a phone number or a shorter account number, so the skill also tells the AI to ask each system for totals only.

## How it works

1. The [Claude skill](skill/weekly-numbers/SKILL.md) tells the AI how to gather last week's counts, using read-only access.
2. The AI writes them to [one small file](sample/snapshot.json).
3. [`render_weekly.py`](render_weekly.py) turns that file into [a page like this one](sample/page.md).
4. A person reads it in about five minutes and decides.

```
python render_weekly.py sample/snapshot.json
```

The sample company is made up. To use it, copy this folder into your project and copy `skill/weekly-numbers` into `.claude/skills/`. Then change the names and counts in the sample file, and set `weeks_before_stop` to whatever your team agrees on.

## What it changed

The process has produced five pages since late November 2026, all in the same format, with last week beside this week and a verdict for each channel.

I can't tell you how much time it saves, because I never timed doing it by hand.

## What I'd do differently

I'd time the manual version once before replacing it. That would have given me a real before and after.
