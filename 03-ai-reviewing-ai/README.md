# AI reviewing AI

**For:** anyone who has to trust work that an AI produced.

## The problem

AI agents write my software, and I don't review code line by line. An AI checking its own work has the same blind spots it had when it did the work. I needed a way to find mistakes that didn't depend on me reading code or on the author being honest with itself.

## What I decided, and why

- **Use reviewers from different companies.** Different models make different mistakes. They can still share some, so this lowers the risk without removing it.
- **Give them all the same contract.** Otherwise each one brings its own idea of what matters.
- **Record what became of every finding.** Otherwise the loudest reviewer looks like the best one.
- **Keep two decisions for a person:** accepting a real problem, and releasing the work.

## How it works

1. Each reviewer gets the [contract](reviewer-contract.md) and a [one-page rubric](rubric.md) that says what failure means for this business.
2. An agent checks each finding, fixes what is real, and records one of [six results](finding-dispositions.md).
3. The reviewers look again, at the new changes only.
4. The [report](review_report.py) shows how many of each reviewer's findings turned out to be real.

```
$ python review_report.py sample/outcomes.jsonl

Reviewer      Real / judged   Share   Not judged
pre-check       19 / 19        100%        3   small sample
vendor-a        31 / 32         97%        0
vendor-b         6 / 16         38%        2   small sample
```

The sample data is made up. The method isn't tied to software. A second AI could review contracts, claims summaries or customer replies under the same contract with a different rubric.

### Three things that catch people out

- **A green check isn't a clean result.** One of our reviewers showed green whether it had found nothing or something serious. Now it reports a count, and a missing count means "no answer yet". It never means zero.
- **A loop can fix its own fixes forever.** [The review loop](../06-factory-line/skills/review-loop/SKILL.md) has rules for when to stop.
- **Reviewers believe what you tell them.** We gave ours a document describing our safety controls. When we checked it against the system, we recorded 82 statements in it as wrong. A reviewer that's told a problem is handled will pass it.

## What it changed

These are real results from 573 reviewed changes, November 10 to December 22, 2026:

| Reviewer | Recorded as real, of the findings that could be judged |
|---|---|
| Main outside reviewer | 319 of 326 (98%) |
| Check that runs before anyone else sees the work | 271 of 274 (99%) |
| A third company's reviewer | 23 of 43 (53%) |

That's why a finding from the first two gets fixed right away and one from the third gets a second look. At least half of all changes settled in one round.

**Read those numbers with care.** The AI agents doing the fixing also recorded the results, and nobody independent checked them.

## What I'd do differently

I'd have a person re-judge a random sample every month, without seeing the recorded answer. I left that out, and it's the weakest part of my evidence. The version here includes it:

```
python review_report.py sample/outcomes.jsonl --audit 10
```
