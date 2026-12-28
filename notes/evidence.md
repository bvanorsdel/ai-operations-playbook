# How the numbers were counted

The real system is private, so you can't check these yourself. What I can do is say exactly how each one was counted and what it doesn't show. All were counted, or counted again, on December 23, 2026, except where noted.

| Claim | How it was counted | What it doesn't show |
|---|---|---|
| 1,749 changes, 119 in March to 476 in November | Merged pull requests listed by GitHub in the current project from February 24, when two earlier projects were combined into it, to the evening of December 23, leaving out 17 made by automated update tools. Months are in UTC | That the factory caused the growth. AI models improved over the same months, and so did my time on the project. A count of changes also says nothing about their value. |
| Helpers naming a model: 134 of 1,309, then 600 of 2,260, then 1,339 of 1,348 | Every attempt to launch a helper in my saved session logs, leaving out types whose model is fixed. The rule was written down on September 9. November 30, the day the script arrived, is left out. The script refused the last nine. | How much money it saved, or how much of the first rise came from the rule. A default model was also set that day. That affects cost, but not whether a helper names a model. |
| Findings recorded as real: 319 of 326, 271 of 274, 23 of 43 | The recorded result of 934 findings from 573 reviewed changes, November 10 to December 22. The three reviewers in the table account for 643 of them. Another 121 came from smaller sources, such as security scans and people, and 170 were never judged, mostly because the problem was already gone. | Whether someone independent would agree. The agents doing the fixing recorded the results, so a needless fix counts as real. It also can't count problems that every reviewer missed. |
| At least half of all changes settled in one review round | The review record of each of the 573 changes, including those with no findings, says how many rounds it took. The median was one. | Whether that is faster than before. There's no fair earlier figure. |
| Recommendations accepted: 775 of 871 (89%) | Single-choice questions in review sessions that started before September 8 | A count I made in September gave 434 of 475 (91%), using a narrower definition. Both support the same decision. |
| The product's briefings: facts backed by a source 35% then 86%, confirmed true 76% then 93%, usefulness 2.85 then 4.13. Later 96% and 410 of 411 | Test orders for twelve prospects. Both versions ran on December 16, 2026, and the rebuilt one ran again on December 22. An AI helper listed each briefing's facts. Up to 40 were drawn from the list by a fixed random draw, and a different AI helper checked each one against the sources the briefing gave, an answer key prepared for that prospect, or its own search. Two AI judges scored usefulness out of 5 without being told what they were reading. Facts whose web page refused the checker are left out of the "backed" figure: 38 of 411 in the last round | AI models did the checking, not people. Twelve prospects is a small set, and one of them was me. Judges are swayed by what else they read that day, so usefulness scores from different days don't compare. Part of the last gain came from a newer AI model. None of it comes from customers' orders |
| Questions per review session: 0.69 before, 0.77 after | 883 questions in 1,288 sessions, then 1,664 in 2,166 | Why. Several other rules changed in the same period. |
| "Less than half the time" for pick-several questions | 12 of 28, from the September count, across every kind of session. The two rows above cover review sessions only. Not counted again. | It's a small number. |
| 84 oversized edits sent back | The check's own log, November 1 to December 22 | |
| Size limit broken five times in one month | My notes from October. Not counted again. | |
| Five weekly pages | The dated pages themselves, November 25 to December 21 | Whether they led to better decisions |
| 296 messages graded, 287 with a stock phrase | My grades from November 19, then a text search of the same messages for the phrases I had complained about and close variants of them. The `sameness.py` in this repo is newer and only matches exact wording. | How another person would have graded them |
| First five messages afterward had no stock phrase | Two test runs in late November | Five messages prove very little |
| 14-hour run: about 3 hours of work, 4 of tool problems, 7 waiting | A write-up made after that run, in October. Not counted again. | Whether later runs were better. I didn't repeat the breakdown. |
| Reddit alerts: about 700 in eight weeks, none worth joining in the last five | The weekly record kept during the experiment, September 17 to mid-November. The last week's count is a minimum. | Whether better phrases would have found more. I judged which conversations were worth joining. |
| Database restored in just under 12 minutes | One rehearsal, on September 1 | How long a real emergency would take |
| Eight pages reported missing from Google that were there | Each page checked one at a time on September 16. The report was last updated on September 3. | Whether they were missing when the report was made. They may well have been. |
| Our versions ran 507, 502, 321 and 49 times | Our usage log, October 31 to December 24. Counted December 24, for review, close-out, checking and building a request, and writing in my voice. | Whether each run was any good. Some may be restarts of the same job. |
| 209 questions and reports sent back | The report checker's own log, November 30 to December 24. It also checks questions, which the version in this repo doesn't. | How many were needless. Nobody checked. |
| 21 changes merged and closed out in about eight hours | A write-up made after that run, on November 13. Not counted again. | What it would have taken without the queue |
| 485 promises, 109 real ones, 41 due within a week | A search of session records, change descriptions and open tasks in November. Not counted again. | How many were missed |
| Three of the first 35 changes | The record kept at each merge, November 24 and 25. Not counted again. | What a different rule would have done |
| 82 statements recorded as wrong | The review of our safety document in November. Not counted again. | Whether any of them let a real problem through |
| A board of 327 lines | A note made when it was tidied in November | |
| Instruction file sizes | The files' own version history | |

## The animation

The [animation on the front page](../README.md#the-factory-in-motion) was drawn by [Gource](https://gource.io), a free tool that turns a project's history into a picture.

- **What moves:** 2,563 saved changes from December 10, 2025 to the last one before the morning of December 24, 2026 (Arizona time). Automatic merges are left out.
- **What the counter counts:** 1,752 merged pull requests in the current project, which began on February 24. That's three more than the figure above because three more merged later that evening. Another 18 made by automated update tools are left out, and so are 45 from February 13 to 24 in the two projects it replaced. Their work still moves on screen, along with earlier work that had no pull requests, while the counter stays at zero.
- **What the colors mean:** each file is sorted by its name and type into code, tests, screens, database, documents or settings. The sorting is automatic, so a few will be in the wrong group. Beams show a file being added, changed or removed.
- **What was changed:** every file and folder name was replaced with a code before drawing, and the top folders were given plain names.
- **What it doesn't show:** whether any of the changes were good. A busy picture is only a busy picture.

## Things I haven't measured

- Time saved per change or per week
- Problems that reached customers, before and after any one check
- Cost per change
