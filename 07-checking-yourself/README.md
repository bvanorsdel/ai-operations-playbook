# Checking yourself

**For:** leaders, and anyone who has started to trust their own set-up. No code needed for most of it.

## The problem

The checks in the other examples look at the work. Nothing was looking at me, or at the system as a whole. Three things kept slipping:

- **Promises.** Work ended with "we'll keep an eye on it", and nobody did.
- **Trust.** It's easy to loosen a rule because things have been going well.
- **Blind spots.** I knew what I wanted the product to do. I couldn't read the code to see whether it did.

## What I decided, and why

- A promise to watch something needs a check and a date, or it gets dropped out loud.
- Before a rule gets looser, we record what the looser rule would have done.
- We grade ourselves against ordinary good practice, and write down the gaps.

## How it works

| Piece | Use it to |
|---|---|
| [Watch list](watch-list.md) and [weekly sweep](skills/weekly-sweep/SKILL.md) | Keep every promise to check something later. [`check_watches.py`](check_watches.py) shows what's due |
| [Scorecard](scorecard-template.md) and a [filled-in example](scorecard-example.md) | See your set-up the way a new head of technology would |
| [Loosening log](loosening-log.md) | Decide with evidence when the AI can do more alone |
| [Intent check](skills/intent-check/SKILL.md) | Find out whether the system does what you think it does |

**Start with the scorecard.** It takes about an hour, and you don't need an AI for it.

## What it changed

- When we first went looking, we found 485 places where someone had promised to watch something. Many were repeats. They came down to 109 real ones, and 41 of those were due within a week.
- Our looser rule for approving changes would have let in three of the first 35. So it wasn't worth much, and we found that out without taking any risk.

[How these were counted](../notes/evidence.md).

I haven't used the intent check recently, so I can't tell you how well this version works.

## What I'd do differently

I'd start the watch list on the first day. Every one of those 485 promises was made in good faith.
